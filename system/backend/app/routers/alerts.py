# -*- coding: utf-8 -*-
"""预警查询与处置。"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AlertRecord, Elderly, SysUser
from ..schemas import HandleAlertIn
from ..security import ROLE_ADMIN, ROLE_WORKER, current_worker, get_current_user, visible_elderly_ids
from .elderly import alert_dict

router = APIRouter(prefix="/api/alerts", tags=["预警"])


@router.get("")
def list_alerts(status_filter: int | None = None,
                db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    stmt = select(AlertRecord).order_by(AlertRecord.alert_time.desc())
    if user.role == ROLE_ADMIN:
        pass
    elif user.role == ROLE_WORKER:
        w = current_worker(user, db)
        if w is None:
            return []
        stmt = stmt.where(AlertRecord.elderly_id.in_(
            select(Elderly.elderly_id).where(Elderly.community_id == w.community_id)))
    else:
        ids = visible_elderly_ids(user, db)
        if not ids:
            return []
        stmt = stmt.where(AlertRecord.elderly_id.in_(ids))
    if status_filter is not None:
        stmt = stmt.where(AlertRecord.status == status_filter)
    return [alert_dict(a) for a in db.scalars(stmt).all()]


@router.post("/{aid}/handle")
def handle_alert(aid: int, body: HandleAlertIn,
                 db: Session = Depends(get_db),
                 user: SysUser = Depends(get_current_user)):
    """处置预警：状态 0 待处理 → 1 处理中 → 2 已关闭，均写入处理人与结果。"""
    if user.role != ROLE_ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "仅社区管理员可处置预警")

    a = db.get(AlertRecord, aid)
    if a is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "预警不存在")
    if a.status == 2:
        raise HTTPException(status.HTTP_409_CONFLICT, "该预警已关闭")

    a.status = body.status
    a.handler_id = user.user_id
    a.handle_time = datetime.now()
    a.handle_remark = body.handle_remark
    db.commit()
    db.refresh(a)
    data = alert_dict(a)
    data["handler_name"] = user.real_name
    return data
