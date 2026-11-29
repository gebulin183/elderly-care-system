# -*- coding: utf-8 -*-
"""报告深度检查：图表编号、章节编号、数字一致性、标点与文字问题。

用法：
    python tools/check_report.py           只检查
    python tools/check_report.py --dump    检查并把全文（含表格）导出到 tmp/report_dump.txt
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "社区智慧养老服务系统-开题报告.docx"
DUMP = ROOT / "tmp" / "report_dump.txt"

ISSUES: list[tuple[str, str]] = []   # (级别, 说明)


def err(msg: str) -> None:
    ISSUES.append(("错误", msg))


def warn(msg: str) -> None:
    ISSUES.append(("建议", msg))


def body_items(doc):
    out = []
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            out.append(Paragraph(child, doc))
        elif child.tag.endswith("}tbl"):
            out.append(Table(child, doc))
    return out


def main() -> None:
    doc = Document(str(DOC))
    items = body_items(doc)

    paras = [(i, it) for i, it in enumerate(items) if isinstance(it, Paragraph)]
    tables = [(i, it) for i, it in enumerate(items) if isinstance(it, Table)]
    text_all = "\n".join(p.text for _, p in paras)

    # ---------------------------------------------------------------- 标题
    heads = [(p.style.name, p.text.strip()) for _, p in paras
             if p.style.name.startswith("Heading")]
    h1 = [t for s, t in heads if s == "Heading 1"]
    print(f"一级标题 {len(h1)} 个：{h1}")

    if h1[:8] != [f"{i}  {name}" for i, name in enumerate(
            ["选题", "选题的背景（问题分析）", "解决思路", "功能与需求分析",
             "数据设计", "关键流程设计", "进度安排与预期成果", "总结与展望"], start=1)]:
        err(f"一级标题序列与预期不符：{h1}")

    # H2 编号必须与所属 H1 一致
    cur = None
    for style, txt in heads:
        if style == "Heading 1":
            m = re.match(r"(\d+)", txt)
            cur = m.group(1) if m else None
        elif style == "Heading 2" and cur:
            m = re.match(r"(\d+)\.(\d+)", txt)
            if not m or m.group(1) != cur:
                err(f"二级标题编号与所属章不一致：{txt}")
            elif m.group(2) == "1" and txt.startswith(f"{cur}.2"):
                err(f"二级编号跳号：{txt}")

    # ---------------------------------------------------------------- 图表
    fig_caps = [p.text.strip() for _, p in paras if re.match(r"^图 \d+\s", p.text.strip())]
    tbl_caps = [p.text.strip() for _, p in paras if re.match(r"^表 \d+\s", p.text.strip())]
    fig_nums = [int(re.match(r"^图 (\d+)", c).group(1)) for c in fig_caps]
    tbl_nums = [int(re.match(r"^表 (\d+)", c).group(1)) for c in tbl_caps]

    print(f"图题注 {len(fig_caps)} 个，编号 {fig_nums}")
    print(f"表题注 {len(tbl_caps)} 个，编号 {tbl_nums}")

    if fig_nums != list(range(1, 8)):
        err(f"图编号不连续或数量不符：{fig_nums}")
    if tbl_nums != list(range(1, 19)):
        err(f"表编号不连续或数量不符：{tbl_nums}")

    # 正文引用（排除题注本身）
    cap_texts = set(fig_caps) | set(tbl_caps)
    body_text = "\n".join(p.text for _, p in paras if p.text.strip() not in cap_texts)
    ref_figs = sorted({int(x) for x in re.findall(r"图\s*(\d+)", body_text)})
    ref_tbls = sorted({int(x) for x in re.findall(r"表\s*(\d+)", body_text)})
    print(f"正文引用图：{ref_figs}")
    print(f"正文引用表：{ref_tbls}")

    # 范围引用（如“表 8 至表 17”）视为覆盖区间
    for m in re.finditer(r"表\s*(\d+)\s*至\s*表\s*(\d+)", body_text):
        a, b = int(m.group(1)), int(m.group(2))
        ref_tbls = sorted(set(ref_tbls) | set(range(a, b + 1)))

    for n in ref_figs:
        if n not in fig_nums:
            err(f"正文引用了不存在的图 {n}")
    for n in ref_tbls:
        if n not in tbl_nums:
            err(f"正文引用了不存在的表 {n}")
    for n in fig_nums:
        if n not in ref_figs:
            warn(f"图 {n} 未被正文引用（只在题注出现）")
    for n in tbl_nums:
        if n not in ref_tbls:
            warn(f"表 {n} 未被正文引用（只在题注出现）")

    # 题注必须紧跟图片/表格：图数量 vs 题注数量
    imgs = len(doc.inline_shapes)
    if imgs != len(fig_caps):
        err(f"内嵌图片 {imgs} 张，但图题注 {len(fig_caps)} 个")

    # 正文表格数 = 全部表格 - 封面信息表
    body_tables = max(0, len(tables) - 1)
    print(f"正文表格 {body_tables} 张（总表格 {len(tables)}，含封面信息表）")
    if body_tables != len(tbl_caps):
        err(f"正文表格 {body_tables} 张，题注 {len(tbl_caps)} 个，不匹配")

    # ------------------------------------------------------------ 数字一致
    schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    n_tables_sql = len(re.findall(r"CREATE TABLE\s+\w+", schema))
    n_fk = len(re.findall(r"FOREIGN KEY", schema))
    data = (ROOT / "sql" / "data.sql").read_text(encoding="utf-8")
    n_rows = 0
    for m in re.finditer(r"INSERT\s+INTO\s+\w+\s*\([^)]*\)\s*VALUES", data, re.I):
        i = m.end()
        depth, in_row = 0, False
        while i < len(data):
            ch = data[i]
            if ch == "'":
                i += 1
                while i < len(data) and data[i] != "'":
                    i += 2 if data[i] == "\\" else 1
            elif ch == "(":
                depth += 1
                if depth == 1:
                    n_rows += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    in_row = False
            elif ch == ";" and depth == 0:
                break
            i += 1

    claims = {
        "10 张表": n_tables_sql == 10,
        "13 个外键": n_fk == 13,
        "281 行": n_rows == 281,
    }
    for k, ok in claims.items():
        print(f"数字校验 {k}: sql 实际={n_tables_sql if '表' in k else n_fk if '外键' in k else n_rows} -> {'OK' if ok else '不符'}")
        if not ok:
            err(f"报告中“{k}”与实际不符")

    # ------------------------------------------------------------ 文字检查
    plain = [p.text for _, p in paras
             if p.style.name == "Normal"
             and not re.match(r"^(图|表)\s*\d+\s", p.text.strip())]
    plain_text = "\n".join(plain)

    for bad, desc in [("的的", "重复助词"), ("了了", "重复助词"),
                      ("，，", "重复逗号"), ("。。", "重复句号"), ("、、", "重复顿号")]:
        if bad in plain_text:
            err(f"发现{desc}（{bad!r}）")

    if re.search(r"[^\s]  [^\s]", plain_text):
        hits = len(re.findall(r"[^\s]  [^\s]", plain_text))
        warn(f"正文中发现 {hits} 处连续双空格（可能是排版残留）")

    stray_dots = len(re.findall(r"(?<!\.)\.\.(?!\.)", plain_text))
    if stray_dots:
        warn(f"发现 {stray_dots} 处非省略号的双句点")

    # 中文引号/括号配对
    if text_all.count("“") != text_all.count("”"):
        err(f"中文双引号不配对：{text_all.count('“')} 个左，{text_all.count('”')} 个右")
    if text_all.count("（") != text_all.count("）"):
        err(f"全角括号不配对：{text_all.count('（')} 左，{text_all.count('）')} 右")

    # 全角数字/字母混排（中文报告里应避免全角）
    full_width = re.findall(r"[０-９Ａ-Ｚａ-ｚ]", text_all)
    if full_width:
        warn(f"发现全角数字/字母 {len(full_width)} 个")

    # 常见错别字（按上下文）
    for word, tip in [("帐户", "应为“账户”"), ("登陆", "应为“登录”"),
                      ("既使", "应为“即使”"), ("按装", "应为“安装”"),
                      ("做为", "应为“作为”")]:
        if word in text_all:
            err(f"疑似错别字：{word}（{tip}）")

    # 英文术语大小写一致性（排除 URL 与代码片段）
    no_url = re.sub(r"https?://\S+", "", text_all)
    for bad, good in [("mysql", "MySQL"), ("spring boot", "Spring Boot"),
                      ("react", "React"), ("jwt", "JWT"), ("restful", "RESTful")]:
        if bad in no_url:
            warn(f"术语大小写不统一：{bad} 应写作 {good}")

    # 空段落
    empties = sum(1 for _, p in paras if not p.text.strip() and not p.runs)
    print(f"空段落 {empties} 个")

    # 摘要与关键词
    if "关键词：" not in text_all:
        err("摘要缺少关键词")
    if "摘　要" not in [p.text for _, p in paras]:
        err("缺少“摘要”标题")

    # ---------------------------------------------------------------- dump
    if "--dump" in sys.argv:
        DUMP.parent.mkdir(parents=True, exist_ok=True)
        lines = []
        for it in items:
            if isinstance(it, Paragraph):
                style = it.style.name
                if it.text.strip() or style.startswith("Heading"):
                    lines.append(f"[{style}] {it.text}")
            else:
                lines.append("[TABLE]")
                for row in it.rows:
                    lines.append("  | " + " | ".join(c.text.replace("\n", " / ")
                                                      for c in row.cells))
        DUMP.write_text("\n".join(lines), encoding="utf-8")
        print(f"\n全文已导出：{DUMP}")

    print()
    if not ISSUES:
        print("未发现问题。")
        return
    for level, msg in ISSUES:
        print(f"  [{level}] {msg}")
    print(f"\n合计：{sum(1 for lv, _ in ISSUES if lv == '错误')} 个错误，"
          f"{sum(1 for lv, _ in ISSUES if lv == '建议')} 条建议")


if __name__ == "__main__":
    main()
