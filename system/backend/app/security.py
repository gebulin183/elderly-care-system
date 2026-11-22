# -*- coding: utf-8 -*-
"""认证与权限：bcrypt 密码、JWT 令牌、角色与数据范围。"""
from __future__ import annotations

from datetime import datetime, timedelta

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import ALGORITHM, SECRET_KEY, TOKEN_EXPIRE_MINUTES
from .database import get_db
from .models import CareWorker, Elderly, FamilyBind, SysUser

bearer = HTTPBearer(auto_error=False)

ROLE_FAMILY, ROLE_WORKER, ROLE_ADMIN = 1, 2, 3
ROLE_NAMES = {ROLE_FAMILY: "家属", ROLE_WORKER: "护工", ROLE_ADMIN: "社区管理员"}


def hash_password(raw: str) -> str:
    return bcrypt.hashpw(raw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(raw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(raw.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_token(user: SysUser) -> str:
    payload = {
        "sub": str(user.user_id),
        "role": user.role,
        "name": user.real_name,
        "exp": datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> SysUser:
    if cred is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "未登录")
    try:
        payload = jwt.decode(cred.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "登录已过期，请重新登录")
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "令牌无效")

    user = db.get(SysUser, int(payload["sub"]))
    if user is None or user.status != 1:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "账号不存在或已停用")
    return user


def require_admin(user: SysUser = Depends(get_current_user)) -> SysUser:
    if user.role != ROLE_ADMIN:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "需要社区管理员权限")
    return user


def require_worker_or_admin(user: SysUser = Depends(get_current_user)) -> SysUser:
    if user.role not in (ROLE_WORKER, ROLE_ADMIN):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "需要护工或管理员权限")
    return user


def current_worker(user: SysUser, db: Session) -> CareWorker | None:
    """账号与护工档案按手机号关联（设计里两者是分开的账号与业务实体）。"""
    return db.scalar(select(CareWorker).where(CareWorker.phone == user.phone))


def visible_elderly_ids(user: SysUser, db: Session) -> list[int]:
    """家属只能看到已绑定老人；护工看本社区；管理员看全部。"""
    if user.role == ROLE_ADMIN:
        return []
    if user.role == ROLE_FAMILY:
        return list(db.scalars(select(FamilyBind.elderly_id).where(
            FamilyBind.user_id == user.user_id, FamilyBind.status == 1)))
    if user.role == ROLE_WORKER:
        worker = current_worker(user, db)
        if worker is None:
            return []
        return list(db.scalars(select(Elderly.elderly_id).where(
            Elderly.community_id == worker.community_id)))
    return []
