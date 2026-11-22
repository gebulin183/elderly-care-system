# -*- coding: utf-8 -*-
"""统计报表与系统管理。"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (AlertRecord, CareWorker, Community, Elderly,
                      HealthRecord, ServiceItem, ServiceOrder, SysUser)
from ..schemas import ElderlyIn
from ..security import ROLE_ADMIN, ROLE_NAMES, get_current_user, require_admin

router = APIRouter(prefix="/api", tags=["统计与管理"])

ORDER_STATUS = {0: "待接单", 1: "已接单", 2: "服务中", 3: "已完成", 4: "已评价", 5: "已取消"}


@router.get("/stats/overview")
def overview(db: Session = Depends(get_db),
             user: SysUser = Depends(get_current_user)):
    elderly_count = db.scalar(select(func.count()).select_from(Elderly)
                              .where(Elderly.status == 1)) or 0
    order_count = db.scalar(select(func.count()).select_from(ServiceOrder)) or 0
    open_alerts = db.scalar(select(func.count()).select_from(AlertRecord)
                            .where(AlertRecord.status != 2)) or 0
    worker_count = db.scalar(select(func.count()).select_from(CareWorker)
                             .where(CareWorker.status == 1)) or 0
    amount = db.scalar(select(func.sum(ServiceOrder.amount))
                       .where(ServiceOrder.status.in_((3, 4)))) or 0

    # 社区维度：用子查询避免一对多 JOIN 造成金额重复累加
    communities = []
    for c in db.scalars(select(Community).order_by(Community.community_id)).all():
        c_elderly = db.scalar(select(func.count()).select_from(Elderly)
                              .where(Elderly.community_id == c.community_id)) or 0
        c_orders = db.scalar(select(func.count()).select_from(ServiceOrder)
                             .join(Elderly, Elderly.elderly_id == ServiceOrder.elderly_id)
                             .where(Elderly.community_id == c.community_id)) or 0
        c_amount = db.scalar(select(func.sum(ServiceOrder.amount))
                             .join(Elderly, Elderly.elderly_id == ServiceOrder.elderly_id)
                             .where(Elderly.community_id == c.community_id,
                                    ServiceOrder.status.in_((3, 4)))) or 0
        c_alerts = db.scalar(select(func.count()).select_from(AlertRecord)
                             .join(Elderly, Elderly.elderly_id == AlertRecord.elderly_id)
                             .where(Elderly.community_id == c.community_id)) or 0
        communities.append({
            "community_id": c.community_id,
            "community_name": c.community_name,
            "elderly_count": c_elderly,
            "order_count": c_orders,
            "amount": float(c_amount),
            "alert_count": c_alerts,
        })

    status_rows = db.execute(
        select(ServiceOrder.status, func.count()).group_by(ServiceOrder.status)).all()
    order_status = [{"status": s, "name": ORDER_STATUS.get(s, "—"), "count": n}
                    for s, n in sorted(status_rows)]

    level_rows = db.execute(
        select(AlertRecord.alert_level, func.count())
        .where(AlertRecord.status != 2).group_by(AlertRecord.alert_level)).all()
    alert_levels = [{"level": int(lv), "name": {1: "提醒", 2: "一般", 3: "紧急"}.get(lv, "—"),
                     "count": n} for lv, n in level_rows]

    # 近 7 天异常体征趋势
    since = date.today() - timedelta(days=6)
    trend_rows = db.execute(
        select(func.date(HealthRecord.measure_time), func.count())
        .where(HealthRecord.is_abnormal == 1,
               HealthRecord.measure_time >= datetime.combine(since, datetime.min.time()))
        .group_by(func.date(HealthRecord.measure_time))).all()
    trend_map = {str(d): n for d, n in trend_rows}
    abnormal_trend = []
    for i in range(7):
        d = since + timedelta(days=i)
        abnormal_trend.append({"date": d.isoformat(), "count": trend_map.get(d.isoformat(), 0)})

    recent_alerts = db.scalars(select(AlertRecord)
                               .where(AlertRecord.status != 2)
                               .order_by(AlertRecord.alert_time.desc()).limit(5)).all()

    return {
        "cards": {
            "elderly_count": elderly_count,
            "order_count": order_count,
            "open_alerts": open_alerts,
            "worker_count": worker_count,
            "amount": float(amount),
        },
        "communities": communities,
        "order_status": order_status,
        "alert_levels": alert_levels,
        "abnormal_trend": abnormal_trend,
        "recent_alerts": [{
            "alert_id": a.alert_id,
            "elderly_name": a.elderly.elderly_name if a.elderly else "",
            "content": a.content,
            "level": a.alert_level,
            "level_name": {1: "提醒", 2: "一般", 3: "紧急"}.get(a.alert_level),
            "time": a.alert_time.strftime("%m-%d %H:%M"),
        } for a in recent_alerts],
    }


@router.get("/users")
def list_users(db: Session = Depends(get_db), _: SysUser = Depends(require_admin)):
    rows = db.scalars(select(SysUser).order_by(SysUser.user_id)).all()
    return [{
        "user_id": u.user_id, "username": u.username, "real_name": u.real_name,
        "phone": u.phone, "role": u.role,
        "role_name": ROLE_NAMES.get(u.role, "—"),
        "community_name": u.community.community_name if u.community else None,
        "status": u.status,
        "last_login_time": u.last_login_time.strftime("%Y-%m-%d %H:%M") if u.last_login_time else None,
    } for u in rows]


@router.post("/items", status_code=201)
def create_item(body: dict, db: Session = Depends(get_db),
                _: SysUser = Depends(require_admin)):
    name = (body.get("item_name") or "").strip()
    if not name:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "项目名称不能为空")
    if db.scalar(select(ServiceItem).where(ServiceItem.item_name == name)):
        raise HTTPException(status.HTTP_409_CONFLICT, "同名服务项目已存在")
    item = ServiceItem(
        item_name=name,
        price=float(body.get("price") or 0),
        duration_min=int(body.get("duration_min") or 60),
        description=body.get("description"),
        status=1,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"item_id": item.item_id, "item_name": item.item_name,
            "price": float(item.price), "duration_min": item.duration_min}
