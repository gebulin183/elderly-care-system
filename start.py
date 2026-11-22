# -*- coding: utf-8 -*-
"""一键启动：初始化数据库 → 启动 API → 自动打开浏览器。

用法：
    python start.py            # 默认 http://127.0.0.1:8000
    set PORT=9000 && python start.py
    set DATABASE_URL=mysql+pymysql://root:密码@127.0.0.1:3306/elderly_care?charset=utf8mb4
"""
from __future__ import annotations

import os
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "system" / "backend"
sys.path.insert(0, str(BACKEND))

PORT = int(os.getenv("PORT", "8000"))


def _open_browser() -> None:
    time.sleep(1.8)
    try:
        webbrowser.open(f"http://127.0.0.1:{PORT}")
    except Exception:  # noqa: BLE001 - 打不开浏览器不影响服务
        pass


def main() -> None:
    import uvicorn

    from app.main import app  # noqa: WPS433 - 需先设置 sys.path

    print("=" * 62)
    print(" 社区智慧养老服务系统")
    print(f"  地址：http://127.0.0.1:{PORT}")
    print(f"  接口文档：http://127.0.0.1:{PORT}/docs")
    print("  演示账号：admin / zhaoming / wangli，密码均为 123456")
    print("=" * 62)

    # 启动前自检数据库，失败时给可操作的提示，而不是丢一大段 traceback
    from sqlalchemy import text

    from app.config import DATABASE_URL
    from app.database import engine

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print(f"  数据库：{DATABASE_URL.split('@')[-1] if '@' in DATABASE_URL else DATABASE_URL}")
    except Exception as exc:  # noqa: BLE001
        print("\n[错误] 数据库连接失败：", exc)
        print("排查顺序：")
        print("  1) MySQL 服务是否启动：Get-Service MySQL84")
        print("  2) system/backend/.env 里的 DATABASE_URL 是否正确")
        print("  3) 忘了密码可运行 tools/reset_mysql_password.ps1（右键以管理员运行）")
        print("  4) 想零依赖演示：把 .env 改名，系统会自动回退 SQLite")
        sys.exit(1)

    if os.getenv("NO_BROWSER") != "1":
        threading.Thread(target=_open_browser, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")

if __name__ == "__main__":
    main()
