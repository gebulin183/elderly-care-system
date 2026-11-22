# -*- coding: utf-8 -*-
"""校验 .drawio 源文件：XML 结构、单元格引用、几何信息、页面尺寸。"""
from __future__ import annotations

import sys
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
DRAWIO = ROOT / "diagrams"


def check_file(path: Path) -> list[str]:
    errs: list[str] = []
    try:
        tree = etree.parse(str(path))
    except etree.XMLSyntaxError as exc:
        return [f"XML 解析失败: {exc}"]

    root = tree.getroot()
    if root.tag != "mxfile":
        errs.append(f"根元素应为 mxfile，实际为 {root.tag}")
    diagrams = root.findall("diagram")
    if len(diagrams) != 1:
        errs.append(f"diagram 数量为 {len(diagrams)}（期望 1）")
    model = root.find("./diagram/mxGraphModel")
    if model is None:
        return errs + ["缺少 mxGraphModel"]

    cells = model.findall("./root/mxCell")
    ids = {c.get("id") for c in cells}
    if "0" not in ids or "1" not in ids:
        errs.append("缺少根单元格 id=0 或 id=1")

    vertices = [c for c in cells if c.get("vertex") == "1"]
    edges = [c for c in cells if c.get("edge") == "1"]
    for e in edges:
        for attr in ("source", "target"):
            ref = e.get(attr)
            if ref and ref not in ids:
                errs.append(f"边 {e.get('id')} 的 {attr}={ref} 不存在")
        if e.find("mxGeometry") is None:
            errs.append(f"边 {e.get('id')} 缺少 mxGeometry")
    for v in vertices:
        geo = v.find("mxGeometry")
        if geo is None:
            errs.append(f"顶点 {v.get('id')} 缺少 mxGeometry")
            continue
        try:
            w = float(geo.get("width", 0))
            h = float(geo.get("height", 0))
        except (TypeError, ValueError):
            errs.append(f"顶点 {v.get('id')} 几何值非法")
            continue
        if w <= 0 or h <= 0:
            errs.append(f"顶点 {v.get('id')} 尺寸为 {w}x{h}")
        if not v.get("style"):
            errs.append(f"顶点 {v.get('id')} 缺少 style")

    pw = float(model.get("pageWidth", 0) or 0)
    ph = float(model.get("pageHeight", 0) or 0)
    if pw <= 0 or ph <= 0:
        errs.append("页面尺寸未设置")

    print(f"  {path.name:32s} 顶点={len(vertices):3d} 边={len(edges):3d} "
          f"页面={int(pw)}x{int(ph)} {'OK' if not errs else 'FAIL'}")
    return errs


def main() -> None:
    files = sorted(DRAWIO.glob("*.drawio"))
    if not files:
        print("未找到 .drawio 文件")
        sys.exit(1)
    print(f"校验 {len(files)} 个 drawio 文件：")
    all_errs = []
    for f in files:
        all_errs += check_file(f)
    print()
    if all_errs:
        for e in all_errs:
            print("  [ERROR]", e)
        sys.exit(1)
    print("全部 drawio 文件结构有效，可直接在 app.diagrams.net 打开。")


if __name__ == "__main__":
    main()
