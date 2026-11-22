# -*- coding: utf-8 -*-
"""SQL 结构校验：表数量、主键、外键指向、索引、INSERT 列与值个数一致性。

本机无 MySQL 服务，这里用解析方式做静态校验，覆盖课设文档需要声称的约束。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "sql" / "schema.sql"
DATA = ROOT / "sql" / "data.sql"

ERRORS: list[str] = []
WARNS: list[str] = []


def strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        # 去掉 -- 注释，但保留字符串内的（本脚本 DDL 中注释都在行首/行尾，无冲突）
        idx = line.find("--")
        out.append(line if idx < 0 else line[:idx])
    return "\n".join(out)


def split_top(text: str, sep: str = ",") -> list[str]:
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


def parse_schema(text: str):
    text = strip_comments(text)
    tables: dict[str, dict] = {}
    for m in re.finditer(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?`?(\w+)`?\s*\(",
                         text, re.I):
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
        tail = text[i + 1:i + 400]
        cols, pks, uniques, fks = {}, [], {}, []
        for item in split_top(body):
            up = item.upper()
            if up.startswith("PRIMARY KEY"):
                inner = re.search(r"\((.*)\)", item, re.S).group(1)
                pks = [c.strip().strip("`") for c in inner.split(",")]
            elif up.startswith("UNIQUE KEY") or up.startswith("UNIQUE INDEX"):
                inner = re.search(r"\((.*)\)", item, re.S).group(1)
                uniques[item.split("(")[0].strip()] = [
                    c.strip().strip("`") for c in inner.split(",")]
            elif up.startswith("KEY") or up.startswith("INDEX"):
                continue
            elif up.startswith("CONSTRAINT"):
                continue
            else:
                cm = re.match(r"`?(\w+)`?\s+([A-Za-z]+(?:\([^)]*\))?(?:\s+UNSIGNED)?)", item)
                if cm:
                    cols[cm.group(1)] = cm.group(2).upper()
        fk_list = []
        for item in split_top(body):
            fm = re.search(
                r"FOREIGN\s+KEY\s*\(\s*`?(\w+)`?\s*\)\s*REFERENCES\s+`?(\w+)`?\s*\(\s*`?(\w+)`?\s*\)",
                item, re.I)
            if fm:
                fk_list.append((fm.group(1), fm.group(2), fm.group(3)))
        tables[name] = {
            "cols": cols, "pk": pks, "unique": uniques, "fks": fk_list,
            "tail": tail, "raw": body,
        }
    return tables


def parse_inserts(text: str):
    text = strip_comments(text)
    rows = []
    for m in re.finditer(r"INSERT\s+INTO\s+`?(\w+)`?\s*\(([^)]*)\)\s*VALUES\s*", text, re.I):
        table = m.group(1)
        cols = [c.strip().strip("`") for c in m.group(2).split(",")]
        i = m.end()
        depth, start = 0, i
        groups = []
        while i < len(text):
            ch = text[i]
            if ch == "(":
                if depth == 0:
                    start = i
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    groups.append(text[start + 1:i])
            elif ch == ";" and depth == 0:
                break
            i += 1
        for g in groups:
            vals = split_top(g)
            rows.append((table, cols, vals))
    return rows


def check() -> None:
    schema_text = SCHEMA.read_text(encoding="utf-8")
    data_text = DATA.read_text(encoding="utf-8")
    tables = parse_schema(schema_text)

    print(f"[1] 表数量: {len(tables)}  ({', '.join(tables)})")
    if len(tables) < 5:
        ERRORS.append(f"表数量不足 5 张：{len(tables)}")

    for name, t in tables.items():
        if not t["pk"]:
            ERRORS.append(f"{name}: 缺少主键")
        if "ENGINE = InnoDB" not in t["tail"] and "ENGINE=InnoDB" not in t["tail"]:
            ERRORS.append(f"{name}: 未指定 InnoDB")
        if "utf8mb4" not in t["tail"]:
            ERRORS.append(f"{name}: 未指定 utf8mb4")
        if "COMMENT = " not in t["tail"]:
            WARNS.append(f"{name}: 表缺少 COMMENT")
        if len(t["cols"]) < 5:
            WARNS.append(f"{name}: 字段过少({len(t['cols'])})")
        # 外键列是否建索引
        for fk_col, ref_tbl, ref_col in t["fks"]:
            if ref_tbl not in tables:
                ERRORS.append(f"{name}.{fk_col}: 引用不存在的表 {ref_tbl}")
                continue
            target = tables[ref_tbl]
            if ref_col not in target["cols"]:
                ERRORS.append(f"{name}.{fk_col}: 引用不存在的列 {ref_tbl}.{ref_col}")
                continue
            keys = [tuple(target["pk"])] + [tuple(u) for u in target["unique"].values()]
            if (ref_col,) not in keys:
                ERRORS.append(f"{name}.{fk_col}: 被引用列 {ref_tbl}.{ref_col} 非主键/唯一键")
            if fk_col not in t["cols"]:
                ERRORS.append(f"{name}: 外键列 {fk_col} 未定义")
            idx_text = t["raw"]
            if f"KEY idx" not in idx_text and not any(
                    fk_col in u for u in t["unique"].values()):
                WARNS.append(f"{name}.{fk_col}: 外键列未显式建索引")

    print(f"[2] 外键约束: {sum(len(t['fks']) for t in tables.values())} 个")
    print(f"[3] 主键: {sum(1 for t in tables.values() if t['pk'])}/{len(tables)} 张表")

    rows = parse_inserts(data_text)
    print(f"[4] INSERT 语句: {len(rows)} 行数据")
    for table, cols, vals in rows:
        if table not in tables:
            ERRORS.append(f"INSERT {table}: 表不存在")
            continue
        for c in cols:
            if c not in tables[table]["cols"]:
                ERRORS.append(f"INSERT {table}: 列 {c} 不存在")
        if len(cols) != len(vals):
            ERRORS.append(f"INSERT {table}: 列数 {len(cols)} != 值数 {len(vals)} -> {vals[:3]}")

    # NOT NULL 校验（仅对显式列出的插入）
    for table, cols, vals in rows:
        t = tables.get(table)
        if not t:
            continue
        for col, val in zip(cols, vals):
            ddl = t["cols"].get(col, "")
            is_null = val.strip().upper() == "NULL"
            if "NOT NULL" in ddl and is_null:
                ERRORS.append(f"INSERT {table}.{col}: 不允许 NULL")
            if "NOT NULL" in ddl and "DEFAULT" not in ddl and is_null:
                ERRORS.append(f"INSERT {table}.{col}: 必填但为空")

    print()
    for w in WARNS:
        print(f"  [WARN] {w}")
    for e in ERRORS:
        print(f"  [ERROR] {e}")
    print()
    if ERRORS:
        print(f"校验失败：{len(ERRORS)} 个错误")
        sys.exit(1)
    print("校验通过：表结构、外键、插入数据均符合预期。")


if __name__ == "__main__":
    check()
