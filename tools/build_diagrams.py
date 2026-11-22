# -*- coding: utf-8 -*-
"""生成课程设计所需的全部图形：PNG（嵌入 Word）+ .drawio（可编辑源文件）。"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagrams import Canvas  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PNG_DIR = os.path.join(ROOT, "diagrams", "png")
DRAW_DIR = os.path.join(ROOT, "diagrams")

# 统一配色
ENT_FILL = "#EAF2FB"
ENT_LINE = "#2F5C8F"
REL_FILL = "#F2F2F2"
REL_LINE = "#4A4A4A"
UC_FILL = "#EAF2FB"
ACT_FILL = "#FFFFFF"
LAYER_FILL = "#F7F9FC"
LAYER_LINE = "#AFC3D9"
ACT_BLUE = "#FCE4D6"
ACT_LINE = "#A55B2A"
GRN_FILL = "#E2EFDA"
GRN_LINE = "#4B7A3A"
HDR_BLUE = "#D6E4F0"
HDR_GRAY = "#E8E8E8"


def save(c: Canvas, stem: str, title: str) -> None:
    os.makedirs(PNG_DIR, exist_ok=True)
    png = os.path.join(PNG_DIR, stem + ".png")
    c.render(png, scale=2)
    c.save_drawio(os.path.join(DRAW_DIR, stem + ".drawio"), title)
    print(f"  {stem:32s} {int(c.w)}x{int(c.h)}  nodes={len(c.nodes):2d}  edges={len(c.edges):2d}")


# ---------------------------------------------------------------------------
# 图 1 系统总体架构图
# ---------------------------------------------------------------------------
def fig_architecture() -> Canvas:
    c = Canvas(1280, 800)
    layers = [
        (40, 40, 1200, 112, "用户层", "Users"),
        (40, 178, 1200, 76, "接入层", "Gateway"),
        (40, 282, 1200, 238, "应用层", "Application"),
    ]
    for (x, y, w, h, cn, en) in layers:
        c.node(f"L{cn}", "rrect", x, y, w, h, fill=LAYER_FILL, stroke=LAYER_LINE,
               swidth=1.2)
        c.node(f"L{cn}t", "text", x + 18, y + 12, 120, 26, text=cn, size=15,
               bold=True, color=ENT_LINE, align="left", valign="middle")
        c.node(f"L{cn}e", "text", x + 18, y + 38, 120, 20, text=en, size=10,
               color="#8A9AAE", align="left")

    # 用户层
    users = [(180, "老人 / 家属端", "Web 与微信小程序"),
             (530, "护工端", "移动端 H5 / PDA"),
             (880, "社区管理端", "Web 后台")]
    for i, (x, t, s) in enumerate(users):
        c.node(f"u{i}", "rrect", x, 62, 320, 72, text=f"{t}\n{s}", size=13,
               fill="#FFFFFF", stroke=ENT_LINE, swidth=1.3)

    # 接入层
    c.node("gw", "rrect", 180, 194, 1020, 44,
           text="Nginx 反向代理 / HTTPS 加密传输 / 静态资源托管 / 接口限流与鉴权",
           size=12.5, fill="#FFFFFF", stroke=ENT_LINE, swidth=1.3)

    # 应用层
    row1 = ["身份认证与权限", "老人档案管理", "健康数据监测", "体检报告管理",
            "服务工单管理", "预警处置", "统计报表"]
    for i, t in enumerate(row1):
        c.node(f"a{i}", "rrect", 180 + i * 148, 316, 136, 64, text=t, size=12.5,
               fill="#FFFFFF", stroke=ENT_LINE, swidth=1.3)
    row2 = [(180, 230, "规则引擎与定时任务"), (430, 230, "消息通知服务"),
            (680, 230, "文件与报告存储"), (930, 230, "操作日志与审计")]
    for i, (x, w, t) in enumerate(row2):
        c.node(f"b{i}", "rrect", x, 412, w, 60, text=t, size=12.5,
               fill="#3C3C3C", stroke="#3C3C3C", color="#FFFFFF")

    # 数据层 / 外部服务
    c.node("Ldata", "rrect", 40, 552, 700, 170, fill=LAYER_FILL,
           stroke=LAYER_LINE, swidth=1.2)
    c.node("Ldatat", "text", 58, 564, 130, 26, text="数据层", size=15, bold=True,
           color=ENT_LINE, align="left")
    c.node("Ldatae", "text", 58, 590, 130, 20, text="Storage", size=10,
           color="#8A9AAE", align="left")
    for i, (x, t, s) in enumerate([(190, "MySQL 8.0", "业务数据"),
                                   (380, "Redis", "缓存 / 会话"),
                                   (570, "MinIO", "报告 / 图片")]):
        c.node(f"d{i}", "rrect", x, 604, 150, 66, text=f"{t}\n{s}", size=12.5,
               fill="#FFFFFF", stroke=ENT_LINE)

    c.node("Lext", "rrect", 770, 552, 470, 170, fill="#FDF7F3",
           stroke="#D9BFAE", swidth=1.2)
    c.node("Lextt", "text", 788, 564, 200, 26, text="外部服务", size=15,
           bold=True, color="#A55B2A", align="left")
    c.node("Lexte", "text", 788, 590, 200, 20, text="Third-party", size=10,
           color="#B99A88", align="left")
    c.node("cloud", "rrect", 800, 618, 410, 90,
           text="短信平台 / 微信服务号推送\n地图定位 / 健康设备接入", size=12.5,
           fill="#FFFFFF", stroke="#A55B2A", swidth=1.3, dash=True)

    # 层间箭头
    c.edge("L用户层", "L接入层", arrow="block", label="HTTPS", lsize=10.5,
           label_dx=6, label_dy=0)
    c.edge("L接入层", "L应用层", arrow="block", label="REST / JSON", lsize=10.5,
           label_dx=6, label_dy=0)
    c.edge("L应用层", "Ldata", arrow="block", label="JDBC / 缓存", lsize=10.5,
           label_dx=6, label_dy=0, points=[(390, 520), (390, 552)])
    c.edge("L应用层", "Lext", arrow="block", label="HTTP 调用", lsize=10.5,
           label_dx=6, label_dy=0, points=[(1000, 520), (1000, 552)])
    c.node("note", "text", 180, 742, 900, 24,
           text="技术要点：前后端分离架构 · RESTful API · JWT 令牌鉴权 · Docker 容器化部署 · 定时规则引擎驱动预警",
           size=11.5, color="#5A5A5A", align="left")
    return c


# ---------------------------------------------------------------------------
# 图 2 功能模块图
# ---------------------------------------------------------------------------
def fig_modules() -> Canvas:
    c = Canvas(1420, 500)
    c.node("root", "rrect", 550, 26, 320, 62, text="社区智慧养老服务系统", size=16,
           bold=True, fill=ENT_LINE, stroke=ENT_LINE, color="#FFFFFF")

    mods = [
        ("老人档案管理", ["老人信息录入", "家属绑定", "档案变更审核", "档案综合查询"]),
        ("健康监测预警", ["体征数据采集", "阈值规则配置", "预警生成通知", "预警处置记录"]),
        ("体检报告管理", ["体检记录录入", "报告扫描上传", "历史指标对比"]),
        ("服务工单管理", ["工单创建派单", "护工接单", "服务过程记录", "工单结算"]),
        ("服务评价管理", ["服务评价", "投诉建议", "评价统计分析"]),
        ("统计报表", ["老人分布统计", "服务量统计", "预警统计"]),
        ("系统管理", ["用户与角色", "社区网格维护", "服务项目维护"]),
    ]
    centers = [145 + i * 184 for i in range(len(mods))]
    bus_y = 122
    for i, (name, children) in enumerate(mods):
        cx = centers[i]
        c.node(f"m{i}", "rrect", cx - 85, 168, 170, 54, text=name, size=12.5,
               bold=True, fill="#FFFFFF", stroke=ENT_LINE, swidth=1.4)
        # 根 -> 模块（经总线）
        c.edge("root", f"m{i}", arrow="none",
               points=[(710, 88), (710, bus_y), (cx, bus_y), (cx, 168)])
        # 模块 -> 子功能（左侧纵向总线）
        spine_x = cx - 100
        for j, ch in enumerate(children):
            cy = 250 + j * 58
            c.node(f"m{i}c{j}", "rrect", cx - 75, cy, 150, 44, text=ch, size=11.5,
                   fill="#F7F9FC", stroke="#8FA9C4", swidth=1.1)
            c.edge(f"m{i}", f"m{i}c{j}", arrow="block",
                   points=[(cx, 222), (cx, 240), (spine_x, 240),
                           (spine_x, cy + 22)], width=1.2)
    return c


# ---------------------------------------------------------------------------
# 图 3 系统用例图
# ---------------------------------------------------------------------------
def fig_usecase() -> Canvas:
    c = Canvas(1330, 930)
    c.node("bd", "rect", 320, 80, 800, 780, fill="#FCFDFE", stroke="#8FA9C4",
           swidth=1.6, dash=True)
    c.node("bdtitle", "text", 320, 88, 800, 28,
           text="社区智慧养老服务系统", size=15, bold=True, color=ENT_LINE)

    def uc(id_, cx, y, text, w=190):
        c.node(id_, "ellipse", cx - w / 2, y, w, 62, text=text, size=12.5,
               fill=UC_FILL, stroke=ENT_LINE, swidth=1.3)

    fam = [("绑定老人档案", 110), ("查看健康数据", 195), ("预约服务", 280),
           ("取消预约", 365), ("评价服务", 450), ("接收预警通知", 535)]
    for i, (t, y) in enumerate(fam):
        uc(f"f{i}", 470, y, t)
    uc("finc", 720, 280, "选择服务项目", w=170)

    wrk = [("查看待办工单", 520), ("上报健康数据", 605), ("完成工单", 690)]
    for i, (t, y) in enumerate(wrk):
        uc(f"w{i}", 720, y, t)

    adm = [("用户与权限管理", 110), ("服务项目维护", 195), ("预警处置", 280),
           ("派单调度", 365), ("统计报表", 450), ("社区网格管理", 535)]
    for i, (t, y) in enumerate(adm):
        uc(f"d{i}", 990, y, t, w=190)

    c.node("ac1", "actor", 150, 250, 60, 100, text="家属 / 老人")
    c.node("ac2", "actor", 150, 620, 60, 100, text="护工")
    c.node("ac3", "actor", 1200, 330, 60, 100, text="社区管理员")

    # 用竖向总线收拢参与者与用例的连线，避免连线穿过其他用例
    for i, y in zip((0, 1, 2, 4, 5), (141, 226, 311, 481, 566)):
        c.edge("ac1", f"f{i}", arrow="none", width=1.2,
               points=[(340, 300), (340, y)])
    for i, y in zip((0, 1, 2), (551, 636, 721)):
        c.edge("ac2", f"w{i}", arrow="none", width=1.2,
               points=[(595, 670), (595, y)])
    for i, y in zip((0, 1, 2, 4, 5), (141, 226, 311, 481, 566)):
        c.edge("ac3", f"d{i}", arrow="none", width=1.2,
               points=[(1150, 380), (1150, y)])

    c.edge("f2", "finc", arrow="open", dashed=True, label="«include»", lsize=11,
           label_dy=-4)
    c.edge("f3", "f2", arrow="open", dashed=True, label="«extend»", lsize=11,
           label_dx=2, label_dy=6)
    c.edge("d3", "d2", arrow="open", dashed=True, label="«extend»", lsize=11,
           label_dx=2, label_dy=6)

    c.node("legend", "text", 330, 806, 780, 24,
           text="注：所有用例均隐含「身份认证」前置条件，图中省略以突出业务用例；虚线箭头表示 include / extend 关系。",
           size=10.5, color="#6A6A6A", align="left")
    return c


# ---------------------------------------------------------------------------
# 图 4 全局 E-R 图
# ---------------------------------------------------------------------------
def fig_er_global() -> Canvas:
    c = Canvas(1520, 940)

    def ent(id_, x, y, cn, en):
        c.node(id_, "rect", x, y, 176, 66, text=f"{cn}\n{en}", size=13,
               fill=ENT_FILL, stroke=ENT_LINE, swidth=1.6)

    def rel(id_, x, y, text, w=120, h=64):
        c.node(id_, "diamond", x, y, w, h, text=text, size=12.5, fill=REL_FILL,
               stroke=REL_LINE, swidth=1.3)

    ent("C", 300, 150, "社区", "community")
    ent("E", 620, 400, "老人档案", "elderly")
    ent("U", 60, 450, "系统用户", "sys_user")
    ent("H", 1150, 180, "健康记录", "health_record")
    ent("A", 1150, 340, "预警记录", "alert_record")
    ent("M", 1300, 450, "体检记录", "exam_record")
    ent("W", 230, 800, "护工", "care_worker")
    ent("O", 620, 800, "服务工单", "service_order")
    ent("S", 1150, 800, "服务项目", "service_item")

    rel("r1", 488, 259, "属于")
    rel("r2", 368, 426, "绑定", w=120, h=64)
    rel("r3", 885, 274, "记录")
    rel("r4", 988, 426, "体检")
    rel("r5", 1178, 261, "预警", w=110, h=56)
    rel("r6", 648, 600, "下单")
    rel("r7", 440, 785, "接单")
    rel("r8", 913, 801, "包含")
    rel("r9", 190, 290, "管辖")

    c.edge("C", "r1", arrow="none", label="1", label_t=0.35, lsize=12.5)
    c.edge("r1", "E", arrow="none", label="N", label_t=0.7, lsize=12.5)
    c.edge("U", "r2", arrow="none", label="M", label_t=0.45, lsize=12.5)
    c.edge("r2", "E", arrow="none", label="N", label_t=0.55, lsize=12.5)
    c.edge("E", "r3", arrow="none", label="1", label_t=0.35, lsize=12.5)
    c.edge("r3", "H", arrow="none", label="N", label_t=0.7, lsize=12.5)
    c.edge("E", "r4", arrow="none", label="1", label_t=0.3, lsize=12.5)
    c.edge("r4", "M", arrow="none", label="N", label_t=0.7, lsize=12.5)
    c.edge("H", "r5", arrow="none", label="1", label_t=0.3, lsize=12.5)
    c.edge("r5", "A", arrow="none", label="N", label_t=0.7, lsize=12.5)
    c.edge("E", "r6", arrow="none", label="1", label_t=0.3, lsize=12.5)
    c.edge("r6", "O", arrow="none", label="N", label_t=0.7, lsize=12.5)
    c.edge("W", "r7", arrow="none", label="1", label_t=0.35, lsize=12.5)
    c.edge("r7", "O", arrow="none", label="N", label_t=0.65, lsize=12.5)
    c.edge("O", "r8", arrow="none", label="N", label_t=0.3, lsize=12.5)
    c.edge("r8", "S", arrow="none", label="1", label_t=0.7, lsize=12.5)
    c.edge("C", "r9", arrow="none", label="1", label_t=0.4, lsize=12.5,
           points=[(300, 183), (250, 183), (250, 290)])
    c.edge("r9", "W", arrow="none", label="N", label_t=0.75, lsize=12.5,
           points=[(250, 350), (250, 790)])

    c.node("tip", "text", 40, 890, 900, 24,
           text="说明：图中省略实体的属性；「绑定」为系统用户与老人之间的多对多联系，"
                "在逻辑设计中拆解为家属绑定表 family_bind。",
           size=10.5, color="#6A6A6A", align="left")
    return c


# ---------------------------------------------------------------------------
# 图 5 核心模块 E-R 图（服务工单，属性内嵌）
# ---------------------------------------------------------------------------
def fig_er_core() -> Canvas:
    c = Canvas(1450, 790)

    def entity(id_, x, y, w, cn, en, attrs):
        h = 46 + len(attrs) * 23 + 8
        c.node(id_, "rect", x, y, w, h, fill="#FFFFFF", stroke=ENT_LINE, swidth=1.7)
        c.node(id_ + "h", "rect", x, y, w, 38, fill=HDR_BLUE, stroke=ENT_LINE,
               swidth=1.7)
        c.node(id_ + "t", "text", x, y + 2, w, 34, text=f"{cn} {en}", size=13.5,
               bold=True, color="#1F3F5C")
        c.node(id_ + "a", "text", x + 12, y + 44, w - 24, h - 48,
               text="\n".join(attrs), size=11.5, color="#2A2A2A", align="left",
               valign="top", line_gap=11)
        return c._by_id[id_]

    entity("E", 70, 300, 300, "老人档案", "elderly",
           ["elderly_id  [PK]", "name / gender", "birth_date / id_card",
            "phone", "care_level", "community_id  [FK]", "address", "guardian_phone",
            "status"])
    entity("O", 540, 300, 320, "服务工单", "service_order",
           ["order_id  [PK]", "order_no  [UK]", "elderly_id  [FK]",
            "worker_id  [FK]", "item_id  [FK]", "appointment_time", "amount",
            "status", "rating", "finish_time", "remark"])
    entity("W", 1080, 80, 300, "护工", "care_worker",
           ["worker_id  [PK]", "name / gender", "phone", "cert_no  [UK]",
            "level", "community_id  [FK]", "avg_score", "status"])
    entity("S", 1080, 560, 300, "服务项目", "service_item",
           ["item_id  [PK]", "item_name  [UK]", "price", "duration_min",
            "description"])

    c.node("r1", "diamond", 400, 380, 120, 64, text="下单", size=12.5,
           fill=REL_FILL, stroke=REL_LINE)
    c.node("r2", "diamond", 900, 150, 120, 64, text="接单", size=12.5,
           fill=REL_FILL, stroke=REL_LINE)
    c.node("r3", "diamond", 880, 500, 120, 64, text="包含", size=12.5,
           fill=REL_FILL, stroke=REL_LINE)

    c.edge("E", "r1", arrow="none", label="1", label_t=0.6, lsize=12.5)
    c.edge("r1", "O", arrow="none", label="N", label_t=0.55, lsize=12.5)
    c.edge("O", "r2", arrow="none", label="N", label_t=0.45, lsize=12.5,
           points=[(700, 300), (700, 182)])
    c.edge("r2", "W", arrow="none", label="1", label_t=0.65, lsize=12.5)
    c.edge("O", "r3", arrow="none", label="N", label_t=0.35, label_dx=4,
           label_dy=-14, lsize=12.5)
    c.edge("r3", "S", arrow="none", label="1", label_t=0.55, lsize=12.5,
           points=[(1000, 532), (1080, 600)])

    c.node("tip", "text", 70, 730, 1100, 40,
           text="说明：属性列于实体框内，[PK] 主键、[UK] 唯一键、[FK] 外键；"
                "一个老人可有多张工单，一名护工可接多张工单，一个服务项目可被多次下单。",
           size=10.5, color="#6A6A6A", align="left")
    return c


# ---------------------------------------------------------------------------
# 图 6 工单状态迁移图
# ---------------------------------------------------------------------------
def fig_state() -> Canvas:
    c = Canvas(1400, 470)

    def st(id_, x, y, text, w=180, h=80):
        c.node(id_, "rrect", x, y, w, h, text=text, size=13, fill=ENT_FILL,
               stroke=ENT_LINE, swidth=1.6)

    st("s0", 110, 80, "待接单")
    st("s1", 380, 80, "已接单")
    st("s2", 650, 80, "服务中")
    st("s3", 920, 80, "已完成")
    st("s4", 1190, 80, "已评价")
    st("sc", 650, 300, "已取消")

    c.node("ini", "ellipse", 44, 102, 34, 34, fill="#3C3C3C", stroke="#3C3C3C")
    c.edge("ini", "s0", arrow="block", points=[(78, 119)], width=1.4)
    c.edge("s0", "s1", arrow="block", label="护工接单", lsize=11, label_dy=-11)
    c.edge("s1", "s2", arrow="block", label="到达签到", lsize=11, label_dy=-11)
    c.edge("s2", "s3", arrow="block", label="服务完成", lsize=11, label_dy=-11)
    c.edge("s3", "s4", arrow="block", label="家属评价", lsize=11, label_dy=-11)
    c.edge("s0", "sc", arrow="block",
           points=[(200, 160), (200, 340), (650, 340)], width=1.4,
           label="超时未接单 / 用户取消", lsize=10.5, label_t=0.55,
           label_dx=30, label_dy=-14)
    c.edge("s1", "sc", arrow="block",
           points=[(470, 160), (470, 250), (740, 250), (740, 300)], width=1.4,
           label="用户取消", lsize=10.5, label_t=0.55, label_dy=-13)

    c.node("note", "text", 60, 420, 1000, 24,
           text="注：状态字段 status 取值 0-5，流转由服务层统一校验，禁止跨状态直接修改。",
           size=10.5, color="#6A6A6A", align="left")
    return c


# ---------------------------------------------------------------------------
# 图 7 健康预警处置流程
# ---------------------------------------------------------------------------
def fig_flow() -> Canvas:
    c = Canvas(1080, 1090)

    def box(id_, y, text, fill=ENT_FILL, line=ENT_LINE, h=64, x=300, w=250):
        c.node(id_, "rrect", x, y, w, h, text=text, size=12.5, fill=fill,
               stroke=line, swidth=1.4)

    def dec(id_, y, text, h=110, x=280, w=290):
        c.node(id_, "diamond", x, y, w, h, text=text, size=12, fill="#F4F4F4",
               stroke=REL_LINE, swidth=1.3)

    box("fg", 40, "定时任务 / 智能设备\n采集体征数据", fill=GRN_FILL, line=GRN_LINE)
    dec("d1", 140, "是否超过\n预警阈值？")
    box("a1", 320, "生成预警记录\n（提醒 / 一般 / 紧急）")
    box("a2", 420, "通知家属与社区管理员\n（短信 / 微信）")
    dec("d2", 520, "是否需\n上门处置？")
    box("a3", 700, "生成服务工单\n（自动派单 / 人工派单）")
    box("a4", 800, "护工上门处置\n回填体征与处理结果")
    box("a5", 900, "关闭预警\n归档处置记录")
    c.node("end", "ellipse", 350, 990, 150, 50, text="结束", size=12,
           fill="#FFFFFF", stroke="#3C3C3C")

    box("n1", 165, "写入健康记录\n（指标正常）", fill="#FAFAFA", line="#8A8A8A",
        x=740, w=240, h=60)
    c.node("nend", "ellipse", 775, 285, 170, 50, text="本次监测结束", size=11.5,
           fill="#FFFFFF", stroke="#8A8A8A")
    box("n2", 545, "管理员电话回访\n记录处置结果", fill="#FAFAFA", line="#8A8A8A",
        x=740, w=240, h=64)

    c.edge("fg", "d1", arrow="block")
    c.edge("d1", "a1", arrow="block", label="是", lsize=11, label_dx=-16)
    c.edge("a1", "a2", arrow="block")
    c.edge("a2", "d2", arrow="block")
    c.edge("d2", "a3", arrow="block", label="是", lsize=11, label_dx=-16)
    c.edge("a3", "a4", arrow="block")
    c.edge("a4", "a5", arrow="block")
    c.edge("a5", "end", arrow="block")

    c.edge("d1", "n1", arrow="block", label="否", lsize=11, label_dy=-10,
           points=[(570, 195), (740, 195)])
    c.edge("n1", "nend", arrow="block")
    c.edge("d2", "n2", arrow="block", label="否", lsize=11, label_dy=-10,
           points=[(570, 575), (740, 575)])
    c.edge("n2", "a5", arrow="block",
           points=[(860, 609), (860, 932), (550, 932)])
    return c


def main() -> None:
    print("生成图形：")
    save(fig_architecture(), "01-系统总体架构图", "系统总体架构图")
    save(fig_modules(), "02-系统功能模块图", "系统功能模块图")
    save(fig_usecase(), "03-系统用例图", "系统用例图")
    save(fig_er_global(), "04-全局E-R图", "全局 E-R 图")
    save(fig_er_core(), "05-核心模块E-R图", "核心模块 E-R 图")
    save(fig_state(), "06-服务工单状态迁移图", "服务工单状态迁移图")
    save(fig_flow(), "07-预警处置流程图", "预警处置流程图")
    print("完成。")


if __name__ == "__main__":
    main()
