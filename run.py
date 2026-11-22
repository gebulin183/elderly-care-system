# -*- coding: utf-8 -*-
"""项目一键入口：重新生成图表与报告，并跑全部校验。

用法：
    python run.py          # 生成 + 校验（默认）
    python run.py build    # 只生成：7 张图 + Word 报告
    python run.py check    # 只校验：SQL / drawio / docx / 报告深度

退出码：0 表示全部通过；非 0 表示有步骤失败（便于接入 CI 或 PyCharm 运行配置）。
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

# Windows 控制台默认是 GBK，输出中文以外的符号容易抛 UnicodeEncodeError
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parent
PY = sys.executable

BUILD_STEPS = [
    ("重画 7 张图（PNG + drawio）", "tools/build_diagrams.py"),
    ("生成 Word 报告", "tools/build_report.py"),
]
CHECK_STEPS = [
    ("SQL 结构校验", "tools/check_sql.py"),
    ("drawio 文件校验", "tools/check_drawio.py"),
    ("文档结构校验", "tools/check_docx.py"),
    ("报告深度校验", "tools/check_report.py"),
]


def run_step(label: str, script: str) -> bool:
    print(f"\n{'=' * 60}\n==> {label}  ({script})\n{'=' * 60}")
    started = time.time()
    code = subprocess.run([PY, str(ROOT / script)], cwd=str(ROOT)).returncode
    print(f"---- {label}：{'通过' if code == 0 else '失败'}"
          f"（{time.time() - started:.1f}s）")
    return code == 0


def main() -> int:
    mode = (sys.argv[1] if len(sys.argv) > 1 else "all").lower()
    if mode not in ("all", "build", "check"):
        print(__doc__)
        return 2

    steps = []
    if mode in ("all", "build"):
        steps += BUILD_STEPS
    if mode in ("all", "check"):
        steps += CHECK_STEPS

    print(f"项目根目录：{ROOT}")
    print(f"Python：{PY}")
    print(f"模式：{mode}（共 {len(steps)} 步）")

    failed = []
    for label, script in steps:
        if not run_step(label, script):
            failed.append(label)

    print(f"\n{'=' * 60}")
    if failed:
        print(f"[FAIL] 失败 {len(failed)} 项：{'、'.join(failed)}")
        return 1
    print(f"[OK] 全部 {len(steps)} 步完成。")
    print("报告：docs/社区智慧养老服务系统-课程设计报告.docx")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
