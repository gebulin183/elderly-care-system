# -*- coding: utf-8 -*-
"""校验生成的 DOCX：结构、图表数量、表格宽度、正文字数。"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.shared import Cm

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "社区智慧养老服务系统-开题报告.docx"

EXPECT_TABLES = 19      # 18 张正文表 + 1 张封面信息表
EXPECT_IMAGES = 7
MAX_W = 14.75           # cm


def main():
    doc = Document(str(DOC))
    paras = doc.paragraphs
    text = "\n".join(p.text for p in paras)

    headings = [(p.style.name, p.text) for p in paras
                if p.style.name.startswith("Heading")]
    tbl_headings = [t for s, t in headings if s == "Heading 1"]

    images = len(doc.inline_shapes)
    tables = doc.tables

    print(f"段落数: {len(paras)}")
    print(f"标题数: {len(headings)}  一级标题: {len(tbl_headings)}")
    print(f"表格数: {len(tables)} (期望 {EXPECT_TABLES})")
    print(f"图片数: {images} (期望 {EXPECT_IMAGES})")

    print("\n一级标题:")
    for t in tbl_headings:
        print("  -", t)

    print("\n图表题注:")
    caps = re.findall(r"^(图 \d+|表 \d+)\s+.+$", text, re.M)
    for line in text.splitlines():
        if re.match(r"^(图|表) \d+", line):
            print("  -", line.strip())

    # 表宽
    bad = []
    for i, t in enumerate(tables):
        widths = []
        for cell in t.rows[0].cells:
            widths.append((cell.width or Cm(0)).cm)
        total = sum(widths)
        if total > MAX_W:
            bad.append((i, round(total, 2)))
    print(f"\n表宽校验: {'全部 ≤ %.2fcm' % MAX_W if not bad else bad}")

    # 内容完整性
    chinese = len(re.findall(r"[\u4e00-\u9fff]", text))
    print(f"正文汉字数(不含表格): {chinese}")
    print(f"含表格汉字数: {chinese + sum(len(re.findall(r'[一-鿿]', c.text)) for t in tables for r in t.rows for c in r.cells)}")

    problems = []
    if len(tables) != EXPECT_TABLES:
        problems.append(f"表格数不符: {len(tables)}")
    if images != EXPECT_IMAGES:
        problems.append(f"图片数不符: {images}")
    if bad:
        problems.append(f"表格超宽: {bad}")
    if "None" in text or "nan" in text:
        problems.append("文档中出现 None/nan 占位")
    for need in ["摘　要", "1  选题", "2  选题的背景（问题分析）", "3  解决思路",
                 "4  功能与需求分析", "5  数据设计", "6  关键流程设计",
                 "7  进度安排与预期成果", "8  总结与展望", "参考文献"]:
        if need not in [p.text for p in paras]:
            problems.append(f"缺少章节: {need}")

    # 注意：本脚本只读，不写任何临时文件（便于在只读路径下校验）

    print()
    if problems:
        for p in problems:
            print("  [ERROR]", p)
        sys.exit(1)
    print("文档结构校验通过。")


if __name__ == "__main__":
    main()
