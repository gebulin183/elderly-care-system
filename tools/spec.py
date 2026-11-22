# -*- coding: utf-8 -*-
"""从 schema.sql 解析表结构，供 Word 报告生成使用（保证文档与脚本一致）。"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "sql" / "schema.sql"


def _split_top(text: str, sep: str = ",") -> list[str]:
    parts, buf, depth, quote = [], [], 0, None
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            buf.append(ch)
        elif ch == sep and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def _strip_comments(text: str) -> str:
    return "\n".join(line.split("--")[0] for line in text.splitlines())


def load_tables() -> list[dict[str, Any]]:
    text = _strip_comments(SCHEMA.read_text(encoding="utf-8"))
    tables: list[dict[str, Any]] = []

    for m in re.finditer(r"CREATE\s+TABLE\s+`?(\w+)`?\s*\(", text, re.I):
        name = m.group(1)
        start = m.end() - 1
        depth, i = 0, start
        while i < len(text):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[start + 1:i]
        tail = text[i + 1:i + 500]
        cm = re.search(r"COMMENT\s*=\s*'([^']*)'", tail)
        table_cn = cm.group(1) if cm else name

        pks: list[str] = []
        uniques: dict[str, list[str]] = {}
        fks: dict[str, tuple[str, str]] = {}
        indexes: list[tuple[str, list[str], bool]] = []

        for item in _split_top(body):
            up = item.upper()
            if up.startswith("PRIMARY KEY"):
                inner = re.search(r"\((.*)\)", item, re.S).group(1)
                pks = [c.strip().strip("`") for c in inner.split(",")]
            elif up.startswith("UNIQUE KEY") or up.startswith("UNIQUE INDEX"):
                nm = re.match(r"UNIQUE\s+(?:KEY|INDEX)\s+`?(\w+)`?", item, re.I).group(1)
                inner = re.search(r"\((.*)\)", item, re.S).group(1)
                cols = [c.strip().strip("`") for c in inner.split(",")]
                uniques[nm] = cols
                indexes.append((nm, cols, True))
            elif up.startswith("KEY") or up.startswith("INDEX"):
                nm = re.match(r"(?:KEY|INDEX)\s+`?(\w+)`?", item, re.I).group(1)
                inner = re.search(r"\((.*)\)", item, re.S).group(1)
                cols = [c.strip().strip("`") for c in inner.split(",")]
                indexes.append((nm, cols, False))
            else:
                fm = re.search(
                    r"FOREIGN\s+KEY\s*\(\s*`?(\w+)`?\s*\)\s*REFERENCES\s+`?(\w+)`?\s*\(\s*`?(\w+)`?\s*\)",
                    item, re.I)
                if fm:
                    fks[fm.group(1)] = (fm.group(2), fm.group(3))

        columns = []
        for item in _split_top(body):
            up = item.upper()
            if up.startswith(("PRIMARY KEY", "UNIQUE", "KEY", "INDEX", "CONSTRAINT",
                              "FOREIGN")):
                continue
            cm2 = re.match(r"`?(\w+)`?\s+([A-Za-z]+(?:\([^)]*\))?(?:\s+UNSIGNED)?)(.*)$",
                           item, re.S)
            if not cm2:
                continue
            col, ctype, rest = cm2.group(1), cm2.group(2), cm2.group(3)
            ctype = re.sub(r"\s+", " ", ctype).upper()
            not_null = "NOT NULL" in rest.upper()
            auto = "AUTO_INCREMENT" in rest.upper()
            dm = re.search(r"DEFAULT\s+(CURRENT_TIMESTAMP|NULL|'[^']*'|[\w.+-]+)", rest, re.I)
            default = dm.group(1) if dm else ""
            cmt = re.search(r"COMMENT\s+'([^']*)'", rest)
            comment = cmt.group(1) if cmt else ""

            cons = []
            if col in pks:
                cons.append("PK")
            for nm, cols in uniques.items():
                if len(cols) == 1 and cols[0] == col:
                    cons.append("UK")
            if col in fks:
                t, c = fks[col]
                cons.append(f"FK→{t}.{c}")
            if not_null:
                cons.append("非空")
            if auto:
                cons.append("自增")
            if default and default.upper() != "NULL":
                cons.append(f"默认 {default}")
            columns.append({
                "name": col, "type": ctype, "constraint": "，".join(cons),
                "comment": comment, "is_pk": col in pks,
            })

        idx_text = []
        if pks:
            idx_text.append(f"PRIMARY({', '.join(pks)})")
        for nm, cols, uni in indexes:
            idx_text.append(f"{nm}({', '.join(cols)})")

        tables.append({
            "name": name, "cn": table_cn, "columns": columns,
            "indexes": idx_text, "fks": fks, "pk": pks,
        })
    return tables


if __name__ == "__main__":
    ts = load_tables()
    print(f"{len(ts)} tables")
    for t in ts:
        print(f"- {t['name']} ({t['cn']}): {len(t['columns'])} cols, "
              f"idx={len(t['indexes'])}, fks={len(t['fks'])}")
        for c in t["columns"][:3]:
            print(f"    {c['name']:16s} {c['type']:18s} {c['constraint']:20s} {c['comment']}")
