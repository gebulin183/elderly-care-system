# -*- coding: utf-8 -*-
"""请求/响应模型。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=64)


class ElderlyIn(BaseModel):
    elderly_name: str
    gender: int = 1
    birth_date: str | None = None          # YYYY-MM-DD
    id_card: str
    phone: str | None = None
    community_id: int
    address: str | None = None
    care_level: int = 1
    guardian_name: str | None = None
    guardian_phone: str | None = None
    status: int = 1


class HealthIn(BaseModel):
    elderly_id: int
    systolic: int | None = None
    diastolic: int | None = None
    heart_rate: int | None = None
    blood_sugar: float | None = None
    spo2: int | None = None
    temperature: float | None = None
    data_source: int = 2


class OrderIn(BaseModel):
    elderly_id: int
    item_id: int
    appointment_time: datetime
    service_address: str | None = None
    remark: str | None = None


class AcceptIn(BaseModel):
    worker_id: int | None = None            # 管理员可指定护工；护工本人可不传


class RateIn(BaseModel):
    rating: int = Field(ge=1, le=5)


class HandleAlertIn(BaseModel):
    status: int = Field(default=2, ge=0, le=2)
    handle_remark: str | None = None
