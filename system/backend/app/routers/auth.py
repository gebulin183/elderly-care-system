# -*- coding: utf-8 -*-
"""登录与当前用户。"""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SysUser
from ..schemas import LoginIn
from ..security import (ROLE_NAMES, create_token, get_current_user,
                        verify_password)

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(SysUser).where(SysUser.username == body.username))
    if user is None or not verify_password(body.password, user.password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "账号或密码错误")
    if user.status != 1:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "账号已停用")

    user.last_login_time = datetime.now()
    db.commit()

    return {
        "token": create_token(user),
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "real_name": user.real_name,
            "role": user.role,
            "role_name": ROLE_NAMES.get(user.role, "未知"),
            "community_id": user.community_id,
            "community_name": user.community.community_name if user.community else None,
        },
    }


@router.get("/me")
def me(user: SysUser = Depends(get_current_user)):
    return {
        "user_id": user.user_id,
        "username": user.username,
        "real_name": user.real_name,
        "role": user.role,
        "role_name": ROLE_NAMES.get(user.role, "未知"),
        "phone": user.phone,
        "community_id": user.community_id,
        "community_name": user.community.community_name if user.community else None,
    }


@router.get("/demo-accounts")
def demo_accounts():
    """登录页用：演示用账号（密码均为 123456）。"""
    return [
        {"username": "admin", "role": "社区管理员", "name": "张建国"},
        {"username": "zhaoming", "role": "家属", "name": "赵明"},
        {"username": "wangli", "role": "护工", "name": "王丽"},
    ]
