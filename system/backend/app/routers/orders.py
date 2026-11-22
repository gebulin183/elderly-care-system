# -*- coding: utf-8 -*-
"""服务工单：状态机、派单、评价；以及基础数据（社区、项目、护工）。"""
from __future__ import annotations

import random
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (CareWorker, Community, Elderly, FamilyBind, ServiceItem,
                      ServiceOrder, SysUser)
from ..schemas import AcceptIn, OrderIn, RateIn
from ..security import (ROLE_ADMIN, ROLE_FAMILY, ROLE_WORKER, current_worker,
                        get_current_user, visible_elderly_ids)

router = APIRouter(prefix="/api", tags=["服务工单"])

STATUS_NAME = {0: "待接单", 1: "已接单", 2: "服务中", 3: "已完成", 4: "已评价", 5: "已取消"}


def order_dict(o: ServiceOrder) -> dict:
    return {
        "order_id": o.order_id,
        "order_no": o.order_no,
        "elderly_id": o.elderly_id,
        "elderly_name": o.elderly.elderly_name if o.elderly else None,
        "community_name": o.elderly.community.community_name if o.elderly and o.elderly.community else None,
        "worker_id": o.worker_id,
        "worker_name": o.worker.worker_name if o.worker else None,
        "item_id": o.item_id,
        "item_name": o.item.item_name if o.item else None,
        "appointment_time": o.appointment_time.strftime("%Y-%m-%d %H:%M"),
        "service_address": o.service_address,
        "amount": float(o.amount or 0),
        "status": o.status,
        "status_name": STATUS_NAME.get(o.status, "—"),
        "rating": o.rating,
        "remark": o.remark,
        "finish_time": o.finish_time.strftime("%Y-%m-%d %H:%M") if o.finish_time else None,
    }


def make_order_no() -> str:
    return "SO" + datetime.now().strftime("%Y%m%d%H%M%S") + f"{random.randint(100, 999)}"


def get_order(db: Session, oid: int) -> ServiceOrder:
    o = db.get(ServiceOrder, oid)
    if o is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "工单不存在")
    return o


def check_visible(o: ServiceOrder, user: SysUser, db: Session) -> None:
    if user.role == ROLE_ADMIN:
        return
    if user.role == ROLE_FAMILY:
        if o.elderly_id not in visible_elderly_ids(user, db):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "无权操作该工单")
        return
    if user.role == ROLE_WORKER:
        w = current_worker(user, db)
        if w is None or o.elderly.community_id != w.community_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "无权操作该社区以外的工单")
        return


def transition(o: ServiceOrder, allowed: tuple[int, ...], action: str) -> None:
    if o.status not in allowed:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"当前状态为「{STATUS_NAME.get(o.status)}」，不能执行{action}",
        )


# --------------------------------------------------------------- 基础数据
@router.get("/communities")
def communities(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    rows = db.scalars(select(Community).order_by(Community.community_id)).all()
    return [{"community_id": c.community_id, "community_name": c.community_name,
             "grid_no": c.grid_no, "manager_name": c.manager_name,
             "manager_phone": c.manager_phone} for c in rows]


@router.get("/items")
def items(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    rows = db.scalars(select(ServiceItem).where(ServiceItem.status == 1)
                      .order_by(ServiceItem.item_id)).all()
    return [{"item_id": i.item_id, "item_name": i.item_name,
             "price": float(i.price), "duration_min": i.duration_min,
             "description": i.description} for i in rows]


@router.get("/workers")
def workers(db: Session = Depends(get_db), user: SysUser = Depends(get_current_user)):
    rows = db.scalars(select(CareWorker).where(CareWorker.status == 1)
                      .order_by(CareWorker.worker_id)).all()
    return [{"worker_id": w.worker_id, "worker_name": w.worker_name,
             "level": w.level, "phone": w.phone,
             "avg_score": float(w.avg_score),
             "community_name": w.community.community_name if w.community else None} for w in rows]


# ------------------------------------------------------------------ 工单
@router.get("/orders")
def list_orders(status_filter: int | None = None, mine: bool = False,
                db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    stmt = select(ServiceOrder).order_by(ServiceOrder.appointment_time.desc())
    if user.role == ROLE_FAMILY:
        ids = visible_elderly_ids(user, db)
        if not ids:
            return []
        stmt = stmt.where(ServiceOrder.elderly_id.in_(ids))
    elif user.role == ROLE_WORKER:
        w = current_worker(user, db)
        if w is None:
            return []
        stmt = stmt.where(
            (ServiceOrder.worker_id == w.worker_id)
            | ((ServiceOrder.worker_id.is_(None))
               & ServiceOrder.elderly_id.in_(select(Elderly.elderly_id)
                                             .where(Elderly.community_id == w.community_id))))
        if mine:
            stmt = stmt.where(ServiceOrder.worker_id == w.worker_id)
    if status_filter is not None:
        stmt = stmt.where(ServiceOrder.status == status_filter)
    return [order_dict(o) for o in db.scalars(stmt).all()]


@router.post("/orders", status_code=201)
def create_order(body: OrderIn, db: Session = Depends(get_db),
                 user: SysUser = Depends(get_current_user)):
    if user.role not in (ROLE_FAMILY, ROLE_ADMIN):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "仅家属或管理员可创建工单")

    elderly = db.get(Elderly, body.elderly_id)
    if elderly is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "老人不存在")
    if user.role == ROLE_FAMILY and body.elderly_id not in visible_elderly_ids(user, db):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "只能为已绑定老人预约")

    item = db.get(ServiceItem, body.item_id)
    if item is None or item.status != 1:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "服务项目不存在或已下架")
    if body.appointment_time < datetime.now():
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "预约时间不能早于当前时间")

    order = ServiceOrder(
        order_no=make_order_no(),
        elderly_id=body.elderly_id,
        worker_id=None,
        item_id=body.item_id,
        appointment_time=body.appointment_time,
        service_address=body.service_address or elderly.address,
        amount=item.price,
        status=0,
        remark=body.remark,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order_dict(order)


@router.post("/orders/{oid}/accept")
def accept_order(oid: int, body: AcceptIn = AcceptIn(),
                 db: Session = Depends(get_db),
                 user: SysUser = Depends(get_current_user)):
    o = get_order(db, oid)
    check_visible(o, user, db)
    transition(o, (0,), "接单")

    if user.role == ROLE_ADMIN:
        if body.worker_id is None:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "管理员接单需指定护工")
        worker = db.get(CareWorker, body.worker_id)
        if worker is None or worker.status != 1:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "护工不存在或不在岗")
    else:
        worker = current_worker(user, db)
        if worker is None:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "当前账号未关联护工档案")

    o.worker_id = worker.worker_id
    o.status = 1
    db.commit()
    db.refresh(o)
    return order_dict(o)


@router.post("/orders/{oid}/start")
def start_order(oid: int, db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    o = get_order(db, oid)
    check_visible(o, user, db)
    transition(o, (1,), "开始服务")
    if user.role == ROLE_WORKER:
        w = current_worker(user, db)
        if w is None or o.worker_id != w.worker_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "只能操作自己接的工单")
    o.status = 2
    db.commit()
    db.refresh(o)
    return order_dict(o)


@router.post("/orders/{oid}/complete")
def complete_order(oid: int, db: Session = Depends(get_db),
                   user: SysUser = Depends(get_current_user)):
    o = get_order(db, oid)
    check_visible(o, user, db)
    transition(o, (2,), "完成服务")
    if user.role == ROLE_WORKER:
        w = current_worker(user, db)
        if w is None or o.worker_id != w.worker_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "只能操作自己接的工单")
    o.status = 3
    o.finish_time = datetime.now()
    db.commit()
    db.refresh(o)
    return order_dict(o)


@router.post("/orders/{oid}/rate")
def rate_order(oid: int, body: RateIn, db: Session = Depends(get_db),
               user: SysUser = Depends(get_current_user)):
    o = get_order(db, oid)
    if user.role not in (ROLE_FAMILY, ROLE_ADMIN):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "仅家属可评价")
    check_visible(o, user, db)
    transition(o, (3,), "评价")

    o.rating = body.rating
    o.status = 4
    if o.worker_id:
        avg = db.scalar(select(func.avg(ServiceOrder.rating)).where(
            ServiceOrder.worker_id == o.worker_id,
            ServiceOrder.rating.is_not(None))) or 0
        worker = db.get(CareWorker, o.worker_id)
        if worker:
            worker.avg_score = round(float(avg), 1)
    db.commit()
    db.refresh(o)
    return order_dict(o)


@router.post("/orders/{oid}/cancel")
def cancel_order(oid: int, db: Session = Depends(get_db),
                 user: SysUser = Depends(get_current_user)):
    o = get_order(db, oid)
    check_visible(o, user, db)
    transition(o, (0, 1), "取消")
    if user.role == ROLE_FAMILY and o.status == 1 and o.worker_id:
        pass  # 已接单也允许家属取消，符合设计里的扩展流程
    o.status = 5
    db.commit()
    db.refresh(o)
    return order_dict(o)
