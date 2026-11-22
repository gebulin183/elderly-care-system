# -*- coding: utf-8 -*-
"""ORM 模型：与报告第 5.3 节的 10 张表一一对应。"""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import (BigInteger, Date, DateTime, ForeignKey, Integer, Numeric,
                        String, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base

# SQLite 的自增主键必须是 INTEGER，这里用变体类型保持两端一致
ID = BigInteger().with_variant(Integer, "sqlite")


class Community(Base):
    __tablename__ = "community"

    community_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    community_name: Mapped[str] = mapped_column(String(64), nullable=False)
    community_code: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    grid_no: Mapped[str] = mapped_column(String(32), nullable=False)
    address: Mapped[str | None] = mapped_column(String(200))
    manager_name: Mapped[str | None] = mapped_column(String(32))
    manager_phone: Mapped[str | None] = mapped_column(String(20))
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class SysUser(Base):
    __tablename__ = "sys_user"

    user_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(100), nullable=False)
    real_name: Mapped[str] = mapped_column(String(32), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    role: Mapped[int] = mapped_column(Integer, default=1)          # 1家属 2护工 3管理员
    community_id: Mapped[int | None] = mapped_column(ID, ForeignKey("community.community_id"))
    status: Mapped[int] = mapped_column(Integer, default=1)
    last_login_time: Mapped[datetime | None] = mapped_column(DateTime)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    community: Mapped[Community | None] = relationship(lazy="joined")


class Elderly(Base):
    __tablename__ = "elderly"

    elderly_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    elderly_name: Mapped[str] = mapped_column(String(32), nullable=False)
    gender: Mapped[int] = mapped_column(Integer, default=1)
    birth_date: Mapped[date | None] = mapped_column(Date)
    id_card: Mapped[str] = mapped_column(String(18), nullable=False, unique=True)
    phone: Mapped[str | None] = mapped_column(String(20))
    community_id: Mapped[int] = mapped_column(ID, ForeignKey("community.community_id"), nullable=False)
    address: Mapped[str | None] = mapped_column(String(200))
    care_level: Mapped[int] = mapped_column(Integer, default=1)     # 1自理 2半自理 3不能自理
    guardian_name: Mapped[str | None] = mapped_column(String(32))
    guardian_phone: Mapped[str | None] = mapped_column(String(20))
    status: Mapped[int] = mapped_column(Integer, default=1)         # 1在册 2迁出 3已故
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    community: Mapped[Community] = relationship(lazy="joined")


class FamilyBind(Base):
    __tablename__ = "family_bind"
    __table_args__ = (UniqueConstraint("elderly_id", "user_id", name="uk_bind_elderly_user"),)

    bind_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    elderly_id: Mapped[int] = mapped_column(ID, ForeignKey("elderly.elderly_id", ondelete="CASCADE"))
    user_id: Mapped[int] = mapped_column(ID, ForeignKey("sys_user.user_id", ondelete="CASCADE"))
    relation: Mapped[str | None] = mapped_column(String(16))
    is_primary: Mapped[int] = mapped_column(Integer, default=0)
    bind_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    status: Mapped[int] = mapped_column(Integer, default=1)


class HealthRecord(Base):
    __tablename__ = "health_record"

    record_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    elderly_id: Mapped[int] = mapped_column(ID, ForeignKey("elderly.elderly_id", ondelete="CASCADE"))
    measure_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.now)
    systolic: Mapped[int | None] = mapped_column(Integer)
    diastolic: Mapped[int | None] = mapped_column(Integer)
    heart_rate: Mapped[int | None] = mapped_column(Integer)
    blood_sugar: Mapped[float | None] = mapped_column(Numeric(4, 1))
    spo2: Mapped[int | None] = mapped_column(Integer)
    temperature: Mapped[float | None] = mapped_column(Numeric(3, 1))
    data_source: Mapped[int] = mapped_column(Integer, default=1)
    is_abnormal: Mapped[int] = mapped_column(Integer, default=0)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class ExamRecord(Base):
    __tablename__ = "exam_record"

    exam_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    elderly_id: Mapped[int] = mapped_column(ID, ForeignKey("elderly.elderly_id", ondelete="CASCADE"))
    exam_date: Mapped[date] = mapped_column(Date, nullable=False)
    hospital: Mapped[str | None] = mapped_column(String(100))
    height: Mapped[float | None] = mapped_column(Numeric(4, 1))
    weight: Mapped[float | None] = mapped_column(Numeric(4, 1))
    bmi: Mapped[float | None] = mapped_column(Numeric(4, 1))
    vision_left: Mapped[float | None] = mapped_column(Numeric(3, 1))
    vision_right: Mapped[float | None] = mapped_column(Numeric(3, 1))
    conclusion: Mapped[str | None] = mapped_column(String(500))
    report_file: Mapped[str | None] = mapped_column(String(255))
    doctor_name: Mapped[str | None] = mapped_column(String(32))
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class CareWorker(Base):
    __tablename__ = "care_worker"

    worker_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    worker_name: Mapped[str] = mapped_column(String(32), nullable=False)
    gender: Mapped[int] = mapped_column(Integer, default=1)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    cert_no: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    level: Mapped[int] = mapped_column(Integer, default=1)
    community_id: Mapped[int] = mapped_column(ID, ForeignKey("community.community_id"), nullable=False)
    avg_score: Mapped[float] = mapped_column(Numeric(2, 1), default=5.0)
    status: Mapped[int] = mapped_column(Integer, default=1)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    community: Mapped[Community] = relationship(lazy="joined")


class ServiceItem(Base):
    __tablename__ = "service_item"

    item_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    item_name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    price: Mapped[float] = mapped_column(Numeric(8, 2), nullable=False)
    duration_min: Mapped[int] = mapped_column(Integer, default=60)
    description: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[int] = mapped_column(Integer, default=1)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class ServiceOrder(Base):
    __tablename__ = "service_order"

    order_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    order_no: Mapped[str] = mapped_column(String(32), nullable=False, unique=True)
    elderly_id: Mapped[int] = mapped_column(ID, ForeignKey("elderly.elderly_id"), nullable=False)
    worker_id: Mapped[int | None] = mapped_column(ID, ForeignKey("care_worker.worker_id"))
    item_id: Mapped[int] = mapped_column(ID, ForeignKey("service_item.item_id"), nullable=False)
    appointment_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    service_address: Mapped[str | None] = mapped_column(String(200))
    amount: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    status: Mapped[int] = mapped_column(Integer, default=0)          # 0待接单…5已取消
    finish_time: Mapped[datetime | None] = mapped_column(DateTime)
    rating: Mapped[int | None] = mapped_column(Integer)
    remark: Mapped[str | None] = mapped_column(String(255))
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    elderly: Mapped[Elderly] = relationship(lazy="joined")
    worker: Mapped[CareWorker | None] = relationship(lazy="joined")
    item: Mapped[ServiceItem] = relationship(lazy="joined")


class AlertRecord(Base):
    __tablename__ = "alert_record"

    alert_id: Mapped[int] = mapped_column(ID, primary_key=True, autoincrement=True)
    elderly_id: Mapped[int] = mapped_column(ID, ForeignKey("elderly.elderly_id", ondelete="CASCADE"))
    record_id: Mapped[int | None] = mapped_column(ID, ForeignKey("health_record.record_id"))
    alert_type: Mapped[int] = mapped_column(Integer, nullable=False)
    alert_level: Mapped[int] = mapped_column(Integer, default=1)
    alert_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    content: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[int] = mapped_column(Integer, default=0)          # 0待处理 1处理中 2已关闭
    handler_id: Mapped[int | None] = mapped_column(ID, ForeignKey("sys_user.user_id"))
    handle_time: Mapped[datetime | None] = mapped_column(DateTime)
    handle_remark: Mapped[str | None] = mapped_column(String(255))
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    elderly: Mapped[Elderly] = relationship(lazy="joined")
