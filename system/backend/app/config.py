# -*- coding: utf-8 -*-
"""运行配置：数据库地址、JWT 密钥、令牌有效期。

优先级：环境变量 > system/backend/.env > 默认 SQLite。
把密码写进 .env 即可切换到设计中的 MySQL，不必改代码。
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]      # system/
DATA_DIR = BASE_DIR / "backend" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
ENV_FILE = BASE_DIR / "backend" / ".env"


def _load_dotenv(path: Path) -> None:
    """极简 .env 解析（KEY=VALUE，支持 # 注释），不引入额外依赖。"""
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key.strip().lstrip("\ufeff"), value)


_load_dotenv(ENV_FILE)

# 默认 SQLite，零配置即可启动；要切到设计中的 MySQL，在 .env 里写：
#   DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/elderly_care?charset=utf8mb4
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(DATA_DIR / 'elderly_care.db').as_posix()}")

SECRET_KEY = os.getenv("SECRET_KEY", "elderly-care-demo-secret-2026")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "720"))
