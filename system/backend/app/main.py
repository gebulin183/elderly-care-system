# -*- coding: utf-8 -*-
"""FastAPI 应用入口：注册路由、初始化演示数据、托管前端静态文件。"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from .config import DATABASE_URL
from .database import IS_SQLITE
from .routers import alerts, auth, elderly, orders, stats
from .seed import ensure_seed

SYSTEM_DIR = Path(__file__).resolve().parents[2]
DIST = SYSTEM_DIR / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_seed()
    yield


app = FastAPI(
    title="社区智慧养老服务系统",
    description="课程设计配套的可运行实现：档案 / 健康监测 / 预警 / 工单 / 统计",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173",
                   "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(elderly.router)
app.include_router(orders.router)
app.include_router(alerts.router)
app.include_router(stats.router)


@app.get("/api/ping")
def ping():
    return {"ok": True, "database": "sqlite" if IS_SQLITE else "mysql"}


if DIST.exists():
    from fastapi.staticfiles import StaticFiles

    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    def spa(full_path: str):
        target = DIST / full_path
        if full_path and target.is_file():
            return FileResponse(target)
        return FileResponse(DIST / "index.html")
else:
    @app.get("/")
    def no_frontend():
        return JSONResponse({
            "message": "后端已启动，但前端尚未构建。",
            "steps": ["cd system/frontend", "npm install", "npm run build", "重新启动本服务"],
            "api_docs": "/docs",
        })
