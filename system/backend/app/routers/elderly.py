# -*- coding: utf-8 -*-
"""老人档案、健康监测、体检记录。"""
from __future__ import annotations

from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (AlertRecord, Community, Elderly, ExamRecord,
                      FamilyBind, HealthRecord, SysUser)
from ..schemas import ElderlyIn, HealthIn
from ..security import (ROLE_ADMIN, ROLE_FAMILY, ROLE_WORKER,
                        get_current_user, visible_elderly_ids)

router = APIRouter(prefix="/api", tags=["档案与健康"])

LEVEL_NAME = {1: "提醒", 2: "一般", 3: "紧急"}


def elderly_dict(e: Elderly) -> dict:
    return {
        "elderly_id": e.elderly_id,
        "elderly_name": e.elderly_name,
        "gender": e.gender,
        "birth_date": e.birth_date.isoformat() if e.birth_date else None,
        "age": (date.today() - e.birth_date).days // 365 if e.birth_date else None,
        "id_card": e.id_card,
        "phone": e.phone,
        "community_id": e.community_id,
        "community_name": e.community.community_name if e.community else None,
        "address": e.address,
        "care_level": e.care_level,
        "care_level_name": {1: "自理", 2: "半自理", 3: "不能自理"}.get(e.care_level, "—"),
        "guardian_name": e.guardian_name,
        "guardian_phone": e.guardian_phone,
        "status": e.status,
        "status_name": {1: "在册", 2: "迁出", 3: "已故"}.get(e.status, "—"),
    }


def health_dict(r: HealthRecord) -> dict:
    return {
        "record_id": r.record_id,
        "measure_time": r.measure_time.strftime("%Y-%m-%d %H:%M"),
        "systolic": r.systolic,
        "diastolic": r.diastolic,
        "heart_rate": r.heart_rate,
        "blood_sugar": float(r.blood_sugar) if r.blood_sugar is not None else None,
        "spo2": r.spo2,
        "temperature": float(r.temperature) if r.temperature is not None else None,
        "data_source": r.data_source,
        "is_abnormal": r.is_abnormal,
    }


def alert_dict(a: AlertRecord) -> dict:
    return {
        "alert_id": a.alert_id,
        "elderly_id": a.elderly_id,
        "elderly_name": a.elderly.elderly_name if a.elderly else None,
        "alert_type": a.alert_type,
        "alert_type_name": {1: "血压异常", 2: "心率异常", 3: "血氧偏低",
                            4: "跌倒", 5: "服务超时"}.get(a.alert_type, "其他"),
        "alert_level": a.alert_level,
        "alert_level_name": LEVEL_NAME.get(a.alert_level, "—"),
        "alert_time": a.alert_time.strftime("%Y-%m-%d %H:%M"),
        "content": a.content,
        "status": a.status,
        "status_name": {0: "待处理", 1: "处理中", 2: "已关闭"}.get(a.status, "—"),
        "handler_name": a.handler_id,
        "handle_time": a.handle_time.strftime("%Y-%m-%d %H:%M") if a.handle_time else None,
        "handle_remark": a.handle_remark,
    }


def ensure_visible(eid: int, user: SysUser, db: Session) -> Elderly:
    e = db.get(Elderly, eid)
    if e is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "老人不存在")
    if user.role != ROLE_ADMIN:
        allowed = visible_elderly_ids(user, db)
        if eid not in allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "无权查看该老人档案")
    return e


def evaluate_health(db: Session, elderly: Elderly, record: HealthRecord) -> list[AlertRecord]:
    """阈值判定：血压/心率/血氧越界即生成分级预警（对应报告 6.2 的判定环节）。"""
    hits: list[tuple[int, int, str]] = []

    if record.systolic and record.diastolic:
        if record.systolic >= 160 or record.diastolic >= 100:
            hits.append((1, 3, f"收缩压 {record.systolic}/{record.diastolic} mmHg，达紧急级别"))
        elif record.systolic >= 140 or record.diastolic >= 90:
            hits.append((1, 2, f"收缩压 {record.systolic}/{record.diastolic} mmHg，超过 140/90 阈值"))

    if record.heart_rate:
        if record.heart_rate > 100 or record.heart_rate < 55:
            hits.append((2, 2, f"心率 {record.heart_rate} 次/分，超出 55~100 区间"))

    if record.spo2:
        if record.spo2 < 90:
            hits.append((3, 3, f"血氧 {record.spo2}%，低于 90%，达紧急级别"))
        elif record.spo2 < 95:
            hits.append((3, 2, f"血氧 {record.spo2}%，低于 95% 阈值"))

    alerts = []
    for alert_type, level, content in hits:
        alert = AlertRecord(
            elderly_id=elderly.elderly_id,
            record_id=record.record_id,
            alert_type=alert_type,
            alert_level=level,
            alert_time=record.measure_time,
            content=content,
            status=0,
        )
        db.add(alert)
        alerts.append(alert)
    return alerts


@router.get("/elderly")
def list_elderly(keyword: str | None = None,
                 community_id: int | None = None,
                 db: Session = Depends(get_db),
                 user: SysUser = Depends(get_current_user)):
    stmt = select(Elderly).where(Elderly.status != 3)
    if user.role != ROLE_ADMIN:
        allowed = visible_elderly_ids(user, db)
        if not allowed:
            return []
        stmt = stmt.where(Elderly.elderly_id.in_(allowed))
    if keyword:
        stmt = stmt.where(Elderly.elderly_name.like(f"%{keyword}%"))
    if community_id:
        stmt = stmt.where(Elderly.community_id == community_id)
    rows = db.scalars(stmt.order_by(Elderly.elderly_id)).all()

    # 附带最近一次体征，列表页可直接看异常
    out = []
    for e in rows:
        latest = db.scalar(select(HealthRecord)
                           .where(HealthRecord.elderly_id == e.elderly_id)
                           .order_by(HealthRecord.measure_time.desc()).limit(1))
        item = elderly_dict(e)
        item["latest"] = health_dict(latest) if latest else None
        out.append(item)
    return out


@router.get("/elderly/{eid}")
def get_elderly(eid: int, db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    e = ensure_visible(eid, user, db)
    binds = db.scalars(select(FamilyBind).where(FamilyBind.elderly_id == eid)).all()
    exams = db.scalars(select(ExamRecord).where(ExamRecord.elderly_id == eid)
                       .order_by(ExamRecord.exam_date.desc())).all()
    data = elderly_dict(e)
    data["binds"] = [{"user_id": b.user_id, "relation": b.relation,
                      "is_primary": b.is_primary} for b in binds]
    data["exams"] = [{
        "exam_id": x.exam_id,
        "exam_date": x.exam_date.isoformat(),
        "hospital": x.hospital,
        "height": float(x.height) if x.height else None,
        "weight": float(x.weight) if x.weight else None,
        "bmi": float(x.bmi) if x.bmi else None,
        "conclusion": x.conclusion,
        "doctor_name": x.doctor_name,
    } for x in exams]
    return data


@router.post("/elderly", status_code=201)
def create_elderly(body: ElderlyIn, db: Session = Depends(get_db),
                   user: SysUser = Depends(get_current_user)):
    if user.role != ROLE_ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "仅管理员可建档")
    if db.scalar(select(Elderly).where(Elderly.id_card == body.id_card)):
        raise HTTPException(status.HTTP_409_CONFLICT, "身份证号已存在")
    if db.get(Community, body.community_id) is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "社区不存在")

    e = Elderly(
        elderly_name=body.elderly_name, gender=body.gender,
        birth_date=date.fromisoformat(body.birth_date) if body.birth_date else None,
        id_card=body.id_card, phone=body.phone,
        community_id=body.community_id, address=body.address,
        care_level=body.care_level, guardian_name=body.guardian_name,
        guardian_phone=body.guardian_phone, status=body.status,
    )
    db.add(e)
    db.commit()
    db.refresh(e)
    return elderly_dict(e)


@router.put("/elderly/{eid}")
def update_elderly(eid: int, body: ElderlyIn, db: Session = Depends(get_db),
                   user: SysUser = Depends(get_current_user)):
    if user.role != ROLE_ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "仅管理员可修改档案")
    e = ensure_visible(eid, user, db)
    e.elderly_name = body.elderly_name
    e.gender = body.gender
    e.birth_date = date.fromisoformat(body.birth_date) if body.birth_date else e.birth_date
    e.phone = body.phone
    e.community_id = body.community_id
    e.address = body.address
    e.care_level = body.care_level
    e.guardian_name = body.guardian_name
    e.guardian_phone = body.guardian_phone
    e.status = body.status
    db.commit()
    db.refresh(e)
    return elderly_dict(e)


@router.get("/elderly/{eid}/health")
def list_health(eid: int, limit: int = Query(30, ge=1, le=200),
                db: Session = Depends(get_db),
                user: SysUser = Depends(get_current_user)):
    ensure_visible(eid, user, db)
    rows = db.scalars(select(HealthRecord).where(HealthRecord.elderly_id == eid)
                      .order_by(HealthRecord.measure_time.desc()).limit(limit)).all()
    return [health_dict(r) for r in reversed(rows)]


@router.post("/health", status_code=201)
def create_health(body: HealthIn, db: Session = Depends(get_db),
                  user: SysUser = Depends(get_current_user)):
    """采集一次体征：写入记录、判定异常、必要时生成预警。"""
    if user.role == ROLE_WORKER:
        pass
    e = ensure_visible(body.elderly_id, user, db)

    rec = HealthRecord(
        elderly_id=body.elderly_id,
        measure_time=datetime.now(),
        systolic=body.systolic, diastolic=body.diastolic,
        heart_rate=body.heart_rate, blood_sugar=body.blood_sugar,
        spo2=body.spo2, temperature=body.temperature,
        data_source=body.data_source, is_abnormal=0,
    )
    db.add(rec)
    db.flush()                       # 先拿到 record_id 供预警引用
    alerts = evaluate_health(db, e, rec)
    if alerts:
        rec.is_abnormal = 1
    db.commit()
    db.refresh(rec)
    return {
        "record": health_dict(rec),
        "alerts": [{"alert_id": a.alert_id, "level": a.alert_level,
                    "content": a.content,
                    "level_name": LEVEL_NAME.get(a.alert_level)} for a in alerts],
    }
