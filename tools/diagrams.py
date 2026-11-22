# -*- coding: utf-8 -*-
"""轻量绘图引擎：同一份图定义同时输出 PNG（用于 Word）与 .drawio 源文件。

坐标单位与 drawio 一致（px，y 向下）。
"""
from __future__ import annotations

import math
import xml.sax.saxutils as sx
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_FALLBACK = r"C:\Windows\Fonts\simhei.ttf"

TEXT = "#1F1F1F"
STROKE = "#3C3C3C"


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, max(6, size))
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, max(6, size))


@dataclass
class Node:
    id: str
    kind: str
    x: float
    y: float
    w: float
    h: float
    text: str = ""
    fill: str = "#FFFFFF"
    stroke: str = STROKE
    swidth: float = 1.4
    dash: bool = False
    size: int = 14
    bold: bool = False
    color: str = TEXT
    align: str = "center"
    valign: str = "middle"
    pad: float = 8
    line_gap: float = 4
    font: str = "Microsoft YaHei"

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    @property
    def cy(self) -> float:
        return self.y + self.h / 2


@dataclass
class Edge:
    src: str
    dst: str
    points: List[Tuple[float, float]] = field(default_factory=list)
    label: str = ""
    label_t: float = 0.5
    label_dx: float = 0.0
    label_dy: float = -9.0
    arrow: str = "none"          # none | open | block
    start_arrow: str = "none"
    dashed: bool = False
    width: float = 1.4
    color: str = STROKE
    lsize: int = 12
    lcolor: str = TEXT
    lbg: bool = True


class Canvas:
    def __init__(self, w: float, h: float, bg: str = "#FFFFFF") -> None:
        self.w = w
        self.h = h
        self.bg = bg
        self.nodes: List[Node] = []
        self.edges: List[Edge] = []
        self._by_id: Dict[str, Node] = {}

    # ------------------------------------------------------------------ api
    def node(self, id: str, kind: str, x: float, y: float, w: float, h: float,
             **kw) -> Node:
        n = Node(id=id, kind=kind, x=x, y=y, w=w, h=h, **kw)
        self.nodes.append(n)
        self._by_id[id] = n
        return n

    def edge(self, src: str, dst: str, **kw) -> Edge:
        e = Edge(src=src, dst=dst, **kw)
        self.edges.append(e)
        return e

    # ------------------------------------------------------------- geometry
    def anchor(self, node: Node, toward: Tuple[float, float]) -> Tuple[float, float]:
        """从 node 中心指向 toward 的射线与节点边界交点。"""
        cx, cy = node.cx, node.cy
        dx, dy = toward[0] - cx, toward[1] - cy
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return cx, cy
        if node.kind in ("ellipse", "cloud"):
            rx, ry = node.w / 2, node.h / 2
            k = 1.0 / math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)
            return cx + dx * k, cy + dy * k
        if node.kind == "diamond":
            hw, hh = node.w / 2, node.h / 2
            k = 1.0 / (abs(dx) / hw + abs(dy) / hh)
            return cx + dx * k, cy + dy * k
        hw, hh = node.w / 2, node.h / 2
        if hw <= 0 or hh <= 0:
            return cx, cy
        scale = min(hw / abs(dx) if dx else float("inf"),
                    hh / abs(dy) if dy else float("inf"))
        return cx + dx * scale, cy + dy * scale

    def route(self, e: Edge) -> List[Tuple[float, float]]:
        src, dst = self._by_id[e.src], self._by_id[e.dst]
        pts = list(e.points)
        first = pts[0] if pts else (dst.cx, dst.cy)
        last = pts[-1] if pts else (src.cx, src.cy)
        start = self.anchor(src, first)
        end = self.anchor(dst, last)
        return [start] + pts + [end]

    # ----------------------------------------------------------------- draw
    def render(self, out_png: str, scale: int = 2) -> None:
        img = Image.new("RGB", (int(self.w * scale), int(self.h * scale)), self.bg)
        d = ImageDraw.Draw(img)

        for n in self.nodes:
            self._draw_node(d, n, scale)
        for e in self.edges:
            self._draw_edge(d, e, scale)

        img.save(out_png, "PNG", optimize=True)

    def _draw_node(self, d: ImageDraw.ImageDraw, n: Node, s: int) -> None:
        box = [n.x * s, n.y * s, (n.x + n.w) * s, (n.y + n.h) * s]
        lw = max(1, int(round(n.swidth * s)))
        if n.kind == "text":
            self._draw_text(d, n, s)
            return
        if n.kind == "actor":
            self._draw_actor(d, n, s)
            return
        if n.kind in ("rect", "rrect"):
            rad = 10 * s if n.kind == "rrect" else 0
            if n.dash:
                d.rounded_rectangle(box, radius=rad, fill=n.fill)
                self._dash_rect(d, box, n.stroke, lw)
            else:
                d.rounded_rectangle(box, radius=rad, fill=n.fill,
                                    outline=n.stroke, width=lw)
        elif n.kind == "ellipse":
            if n.dash:
                d.ellipse(box, fill=n.fill)
                self._dash_ellipse(d, box, n.stroke, lw)
            else:
                d.ellipse(box, fill=n.fill, outline=n.stroke, width=lw)
        elif n.kind == "cloud":
            self._draw_cloud(d, n, s, lw)
        elif n.kind == "diamond":
            pts = [(n.cx * s, n.y * s), ((n.x + n.w) * s, n.cy * s),
                   (n.cx * s, (n.y + n.h) * s), (n.x * s, n.cy * s)]
            d.polygon(pts, fill=n.fill)
            d.line(pts + [pts[0]], fill=n.stroke, width=lw, joint="curve")
        self._draw_text(d, n, s)

    def _draw_cloud(self, d: ImageDraw.ImageDraw, n: Node, s: int, lw: int) -> None:
        cx, cy, w, h = n.cx * s, n.cy * s, n.w * s, n.h * s
        radius = int(min(w, h) * 0.26)
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                            radius=radius, fill=n.fill, outline=n.stroke, width=lw)
        bumps = [(-0.30, 0.00, 0.20), (0.00, -0.10, 0.24), (0.30, 0.00, 0.20),
                 (-0.15, 0.12, 0.18), (0.15, 0.12, 0.18)]
        for ox, oy, r in bumps:
            bx, by = cx + ox * w, cy + oy * h
            rr = r * min(w, h) / 2
            d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=n.fill,
                      outline=n.stroke, width=lw)
        d.rounded_rectangle([cx - w / 2 + 2, cy - h / 2 + 2,
                             cx + w / 2 - 2, cy + h / 2 - 2],
                            radius=radius, fill=n.fill)

    def _draw_actor(self, d: ImageDraw.ImageDraw, n: Node, s: int) -> None:
        cx = n.cx * s
        top = n.y * s + 2 * s
        lw = max(2, int(round(1.6 * s)))
        head_r = 8 * s
        d.ellipse([cx - head_r, top, cx + head_r, top + 2 * head_r],
                  outline=n.stroke, width=lw)
        neck = top + 2 * head_r
        hip = neck + 30 * s
        d.line([cx, neck, cx, hip], fill=n.stroke, width=lw)
        d.line([cx - 18 * s, neck + 11 * s, cx + 18 * s, neck + 11 * s],
               fill=n.stroke, width=lw)
        d.line([cx, hip, cx - 13 * s, hip + 20 * s], fill=n.stroke, width=lw)
        d.line([cx, hip, cx + 13 * s, hip + 20 * s], fill=n.stroke, width=lw)
        if n.text:
            f = _font(int(14 * s), True)
            d.multiline_text((cx, (n.y + 72) * s), n.text, font=f,
                             fill=n.color, anchor="mt", align="center",
                             spacing=3 * s)

    def _draw_text(self, d: ImageDraw.ImageDraw, n: Node, s: int) -> None:
        if not n.text:
            return
        size = int(n.size * s)
        f = _font(size, n.bold)
        max_w = (n.w - 2 * n.pad) * s
        lines = self._wrap(n.text, f, max_w)
        lh = size + n.line_gap * s
        total = lh * len(lines) - n.line_gap * s
        if n.valign == "top":
            y = n.y * s + n.pad * s
        elif n.valign == "bottom":
            y = (n.y + n.h) * s - n.pad * s - total
        else:
            y = n.cy * s - total / 2
        if n.align == "left":
            x = n.x * s + n.pad * s
            anchor = "lt"
        elif n.align == "right":
            x = (n.x + n.w) * s - n.pad * s
            anchor = "rt"
        else:
            x = n.cx * s
            anchor = "mt"
        for line in lines:
            d.text((x, y), line, font=f, fill=n.color, anchor=anchor)
            y += lh

    def _wrap(self, text: str, f: ImageFont.FreeTypeFont, max_w: float) -> List[str]:
        out: List[str] = []
        for raw in text.split("\n"):
            if not raw:
                out.append("")
                continue
            if f.getlength(raw) <= max_w:
                out.append(raw)
                continue
            cur = ""
            for ch in raw:
                if f.getlength(cur + ch) > max_w and cur:
                    out.append(cur)
                    cur = ch
                else:
                    cur += ch
            if cur:
                out.append(cur)
        return out

    def _dash_rect(self, d, box, color, lw):
        x0, y0, x1, y1 = box
        seg, gap = 8, 6
        for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1),
                                 (x1, y1, x0, y1), (x0, y1, x0, y0)):
            length = math.hypot(bx - ax, by - ay)
            if length < 1:
                continue
            n = int(length // (seg + gap)) + 1
            for i in range(n):
                t0 = i * (seg + gap) / length
                t1 = min(1.0, (i * (seg + gap) + seg) / length)
                if t1 <= t0 or t0 > 1:
                    continue
                d.line([ax + (bx - ax) * t0, ay + (by - ay) * t0,
                        ax + (bx - ax) * t1, ay + (by - ay) * t1],
                       fill=color, width=lw)

    def _dash_ellipse(self, d, box, color, lw):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        steps = 120
        for i in range(0, steps, 2):
            a0 = 2 * math.pi * i / steps
            a1 = 2 * math.pi * (i + 1) / steps
            d.line([cx + rx * math.cos(a0), cy + ry * math.sin(a0),
                    cx + rx * math.cos(a1), cy + ry * math.sin(a1)],
                   fill=color, width=lw)

    def _draw_edge(self, d: ImageDraw.ImageDraw, e: Edge, s: int) -> None:
        pts = [(p[0] * s, p[1] * s) for p in self.route(e)]
        lw = max(1, int(round(e.width * s)))
        if e.dashed:
            for i in range(len(pts) - 1):
                self._dash_seg(d, pts[i], pts[i + 1], e.color, lw)
        else:
            d.line(pts, fill=e.color, width=lw, joint="curve")
        if e.arrow != "none":
            self._arrow(d, pts[-2], pts[-1], e.color, lw, e.arrow, s)
        if e.start_arrow != "none":
            self._arrow(d, pts[1], pts[0], e.color, lw, e.start_arrow, s)
        if e.label:
            self._edge_label(d, e, pts, s)

    def _dash_seg(self, d, a, b, color, lw):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        if length < 1:
            return
        seg, gap = 7, 5
        n = int(length // (seg + gap)) + 1
        for i in range(n):
            t0 = i * (seg + gap) / length
            t1 = min(1.0, (i * (seg + gap) + seg) / length)
            if t0 >= 1:
                break
            d.line([a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0,
                    a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1],
                   fill=color, width=lw)

    def _arrow(self, d, a, b, color, lw, kind, s):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        size = 9 * s
        spread = math.radians(22)
        p1 = (b[0] - size * math.cos(ang - spread),
              b[1] - size * math.sin(ang - spread))
        p2 = (b[0] - size * math.cos(ang + spread),
              b[1] - size * math.sin(ang + spread))
        if kind == "block":
            d.polygon([b, p1, p2], fill=color)
        else:
            d.line([b, p1], fill=color, width=lw)
            d.line([b, p2], fill=color, width=lw)

    def _edge_label(self, d, e: Edge, pts, s: int) -> None:
        total = 0.0
        seglens = []
        for i in range(len(pts) - 1):
            ln = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            seglens.append(ln)
            total += ln
        target = total * e.label_t
        acc = 0.0
        pos = pts[0]
        for i, ln in enumerate(seglens):
            if acc + ln >= target or i == len(seglens) - 1:
                f = 0 if ln == 0 else (target - acc) / ln
                pos = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
                       pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
                break
            acc += ln
        x, y = pos[0] + e.label_dx * s, pos[1] + e.label_dy * s
        f = _font(int(e.lsize * s), False)
        text = e.label
        bb = d.textbbox((x, y), text, font=f, anchor="mm")
        if e.lbg:
            pad = 2 * s
            d.rectangle([bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad],
                        fill="#FFFFFF")
        d.text((x, y), text, font=f, fill=e.lcolor, anchor="mm")

    # --------------------------------------------------------------- drawio
    def save_drawio(self, out_path: str, name: str) -> None:
        cells: List[str] = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        for n in self.nodes:
            cells.append(self._drawio_node(n))
        for i, e in enumerate(self.edges):
            cells.append(self._drawio_edge(e, i))
        xml = (
            f'<mxfile host="app.diagrams.net" agent="dsh" version="24.7.17" type="device">'
            f'<diagram id="d-{abs(hash(name)) % 10**8}" name="{sx.escape(name)}">'
            f'<mxGraphModel dx="1600" dy="1000" grid="1" gridSize="10" guides="1" '
            f'tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
            f'pageWidth="{int(self.w)}" pageHeight="{int(self.h)}" math="0" shadow="0">'
            f'<root>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>'
        )
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(xml)

    def _drawio_node(self, n: Node) -> str:
        base = (f"whiteSpace=wrap;html=1;fillColor={n.fill};strokeColor={n.stroke};"
                f"strokeWidth={n.swidth};fontSize={n.size};fontColor={n.color};"
                f"fontFamily=Microsoft YaHei;verticalAlign={n.valign};"
                f"align={n.align};spacing={int(n.pad)};")
        if n.bold:
            base += "fontStyle=1;"
        if n.dash:
            base += "dashed=1;"
        if n.kind == "rrect":
            base = "rounded=1;arcSize=8;absoluteArcSize=0;" + base
        elif n.kind == "rect":
            base = "rounded=0;" + base
        elif n.kind == "text":
            base = (f"text;html=1;strokeColor=none;fillColor=none;align={n.align};"
                    f"verticalAlign={n.valign};fontSize={n.size};fontColor={n.color};"
                    f"fontFamily=Microsoft YaHei;spacing={int(n.pad)};"
                    + ("fontStyle=1;" if n.bold else ""))
        elif n.kind == "ellipse":
            base = "ellipse;" + base
        elif n.kind == "diamond":
            base = "rhombus;" + base
        elif n.kind == "cloud":
            base = "ellipse;shape=cloud;" + base
        elif n.kind == "actor":
            base = ("shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;"
                    "html=1;outlineConnect=0;fontColor=#1F1F1F;fontSize=14;"
                    "fontFamily=Microsoft YaHei;")
        return (f'<mxCell id="{n.id}" value="{self._html(n.text)}" style="{base}" '
                f'vertex="1" parent="1"><mxGeometry x="{self._r(n.x)}" '
                f'y="{self._r(n.y)}" width="{self._r(n.w)}" '
                f'height="{self._r(n.h)}" as="geometry"/></mxCell>')

    def _drawio_edge(self, e: Edge, idx: int) -> str:
        style = (f"edgeStyle=none;rounded=0;html=1;"
                 f"endArrow={self._arrow_style(e.arrow)};"
                 f"startArrow={self._arrow_style(e.start_arrow)};"
                 f"strokeColor={e.color};strokeWidth={e.width};fontSize={e.lsize};"
                 f"fontColor={e.lcolor};labelBackgroundColor=#FFFFFF;"
                 f"fontFamily=Microsoft YaHei;")
        if e.dashed:
            style += "dashed=1;"
        pts = "".join(f'<mxPoint x="{self._r(p[0])}" y="{self._r(p[1])}"/>'
                      for p in e.points)
        geo = ('<mxGeometry relative="1" as="geometry">'
               + (f'<Array as="points">{pts}</Array>' if pts else "")
               + "</mxGeometry>")
        eid = f"e-{e.src}-{e.dst}-{idx}"
        return (f'<mxCell id="{eid}" value="{self._html(e.label)}" style="{style}" '
                f'edge="1" parent="1" source="{e.src}" target="{e.dst}">{geo}</mxCell>')

    @staticmethod
    def _arrow_style(a: str) -> str:
        return {"none": "none", "open": "open", "block": "block"}.get(a, "none")

    @staticmethod
    def _html(text: str) -> str:
        return sx.escape(text).replace("\n", "&lt;br&gt;")

    @staticmethod
    def _r(v: float) -> str:
        return str(int(round(v)))
