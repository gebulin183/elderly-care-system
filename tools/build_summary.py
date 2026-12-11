# -*- coding: utf-8 -*-
"""生成《社区智慧养老服务系统》项目总结报告（DOCX）。

与开题报告共用同一套排版函数（tools/build_report.py），
数据规模、接口清单等均来自实际运行结果。
"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_report as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "项目总结报告.docx"

SONG, HEI, KAI, EN = R.SONG, R.HEI, R.KAI, R.EN
INK, ACCENT, GRAY = R.INK, R.ACCENT, R.GRAY
C = WD_ALIGN_PARAGRAPH.CENTER
L = WD_ALIGN_PARAGRAPH.LEFT


# ---------------------------------------------------------------------------
# 本报告专用的小工具
# ---------------------------------------------------------------------------
def figure_file(doc: Document, path: Path, caption: str, width: float = 14.6) -> None:
    p = doc.add_paragraph()
    p.alignment = C
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(2)
    pf.keep_with_next = True
    pf.first_line_indent = Pt(0)
    p.add_run().add_picture(str(path), width=Cm(width))

    cap = doc.add_paragraph()
    cap.alignment = C
    cap.paragraph_format.space_after = Pt(10)
    cap.paragraph_format.first_line_indent = Pt(0)
    R.cn_run(cap.add_run(caption), font=HEI, size=10.5)


def code_block(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = L
    pf = p.paragraph_format
    pf.left_indent = Cm(0.74)
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.15
    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        R.cn_run(p.add_run(line), font=SONG, size=9, color=GRAY)


_orig_h1 = R.h1
_orig_h2 = R.h2


def h1(doc: Document, text: str) -> None:
    """章标题：用段前分页代替空段落分页，避免多出一张空白页。"""
    p = _orig_h1(doc, text, page_break=False)
    p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True


def h2(doc: Document, text: str) -> None:
    p = _orig_h2(doc, text)
    p.paragraph_format.keep_with_next = True


R.h1 = h1
R.h2 = h2


def keep_table(doc: Document, tbl) -> None:
    """整表不跨页：行内禁止断行，行间保持同页，表格前的标题一并跟随。"""
    rows = tbl.rows
    for i, row in enumerate(rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if i < len(rows) - 1:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    prev = tbl._tbl.getprevious()
    if prev is not None and prev.tag == qn("w:p"):
        Paragraph(prev, doc).paragraph_format.keep_with_next = True


def bullets(doc: Document, items: list[str], size: float = 12) -> None:
    for it in items:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Pt(size * 2)
        pf.first_line_indent = Pt(-size)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.5
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        R.cn_run(p.add_run("· " + it), font=SONG, size=size)


# ---------------------------------------------------------------------------
# 封面 / 摘要
# ---------------------------------------------------------------------------
def cover(doc: Document) -> None:
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = C
    R.cn_run(p.add_run("项 目 总 结 报 告"), font=HEI, size=34, bold=True, color=ACCENT)

    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.space_after = Pt(4)
    R.cn_run(p.add_run("社区智慧养老服务系统"), font=HEI, size=24, bold=True)

    p = doc.add_paragraph()
    p.alignment = C
    R.cn_run(p.add_run("—— 从开题设计到可运行原型"), font=KAI, size=15, color=GRAY)

    for _ in range(4):
        doc.add_paragraph()

    info = [("课程名称", "数据库系统概论"),
            ("专业班级", "　　　　　　　　　　　　　"),
            ("学生姓名", "　　　　　　　　　　　　　"),
            ("学　　号", "　　　　　　　　　　　　　"),
            ("指导教师", "　　　　　　　　　　　　　")]
    tbl = doc.add_table(rows=len(info), cols=2)
    tbl.alignment = 1
    for i, (k, v) in enumerate(info):
        row = tbl.rows[i]
        row.cells[0].width = Cm(3.6)
        row.cells[1].width = Cm(7.2)
        R.cell_text(row.cells[0], k + "：", size=12, align=WD_ALIGN_PARAGRAPH.RIGHT)
        R.cell_text(row.cells[1], v, size=12)

    for _ in range(5):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = C
    R.cn_run(p.add_run("2026 年 11 月"), font=SONG, size=12, color=GRAY)


def abstract(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = C
    p.paragraph_format.space_after = Pt(12)
    R.cn_run(p.add_run("摘　要"), font=HEI, size=18, bold=True, color=ACCENT)

    R.para(doc, "本报告总结《社区智慧养老服务系统》课程设计从选题、设计到实现的完整过程。"
                "项目以社区居家养老为场景，围绕“档案—体征—预警—工单—统计”五条业务主线，"
                "完成了 10 张表的关系数据库设计与 7 张图的系统建模，并在同一套表结构上实现了"
                "一套可运行的 Web 原型：后端 FastAPI + SQLAlchemy，前端 React + Vite，数据库 MySQL 8.4。")
    R.para(doc, "原型支持三类角色登录（家属、护工、社区管理员）、按角色与社区的数据权限隔离、"
                "体征录入与阈值自动判警、工单六状态流转、预警处置闭环与社区维度统计。"
                "演示数据由脚本按固定随机种子生成，规模为 4 个社区、16 位老人、50 张工单、"
                "118 条体征与 31 条预警，写库与 SQL 脚本同源，保证可复现。")
    R.para(doc, "报告最后给出自动校验与接口实测结果、运行部署说明，并复盘了开发过程中遇到的"
                "十个典型问题及其处理方式，供后续维护与答辩参考。")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    R.cn_run(p.add_run("关键词："), font=SONG, size=12, bold=True)
    R.cn_run(p.add_run("社区养老；数据库设计；FastAPI；React；MySQL；原型实现"), font=SONG, size=12)


# ---------------------------------------------------------------------------
# 第一章 项目概况
# ---------------------------------------------------------------------------
def ch1(doc: Document) -> None:
    R.h1(doc, "一、项目概况")

    R.h2(doc, "1.1 选题与目标")
    R.para(doc, "课程设计选题为“社区智慧养老服务系统”。我国居家养老占绝对多数，社区成为养老服务的事实上的"
                "组织单元，但多数社区仍以纸质台账加微信群的方式管理：健康数据不留痕、服务过程不可追溯、"
                "异常情况靠家属主动报告。本项目的目标是用一套关系数据库把这些环节串起来，并用可运行的原型"
                "验证设计的可行性。")
    R.para(doc, "具体目标有三条：一是完成满足第三范式的表结构设计，覆盖档案、健康、工单、预警四类核心数据；"
                "二是用 E-R 图与用例图把业务关系表达清楚；三是在同一套表结构上做出能登录、能操作、能看到统计的"
                "系统，避免“文档与实现两张皮”。")

    R.h2(doc, "1.2 完成度对照")
    t = R.table(doc,
                ["题目要求", "完成情况", "证据"],
                [["选题与背景", "完成，结合居家养老现状归纳三条痛点", "开题报告第 1、2 章"],
                 ["解决思路与技术", "完成，给出分层架构与 4 个关键技术点", "开题报告第 3 章、图 1"],
                 ["功能与需求分析", "完成，3 类角色、7 个模块、非功能需求", "开题报告第 4 章、图 2"],
                 ["用例图", "完成，3 个参与者、16 个用例、include/extend", "开题报告 图 3"],
                 ["至少 5 张表", "完成 10 张表，13 个外键", "sql/schema.sql"],
                 ["E-R 图与表设计", "完成全局 E-R（9 实体 9 联系）与核心模块带属性 E-R", "开题报告 图 4、图 5；本报告 2.3 节"],
                 ["drawio 画图", "完成，7 个 .drawio 可在 app.diagrams.net 打开", "diagrams/"],
                 ["可运行系统", "额外完成，含鉴权、权限隔离、预警闭环、统计看板", "system/、第 3、5 章"]],
                [3.4, 7.6, 3.6], caption="表 1  题目要求与完成情况")
    keep_table(doc, t)

    R.h2(doc, "1.3 交付物清单")
    t = R.table(doc,
                ["交付物", "内容", "位置"],
                [["开题报告", "28 页，含 18 张表、7 张图，覆盖选题、需求、设计与进度", "docs/社区智慧养老服务系统-开题报告.docx"],
                 ["系统图", "架构图、功能模块图、用例图、全局 E-R、核心模块 E-R、状态迁移、预警流程", "diagrams/*.drawio + png/"],
                 ["数据库脚本", "10 张表、13 个外键、CHECK 约束、组合索引、1 个视图", "sql/schema.sql"],
                 ["演示数据", "281 行，覆盖全部状态；由脚本生成并可一键重建", "sql/data.sql、tools/seed_demo.py"],
                 ["可运行系统", "FastAPI 后端 + React 前端 + MySQL，单端口托管", "system/"],
                 ["工具链", "绘图、报告生成、SQL/文档/报告的自动校验", "tools/、run.py"],
                 ["本报告", "实现总结、数据库设计（含 E-R 图）、测试记录与问题复盘", "docs/项目总结报告.docx"]],
                [3.2, 7.4, 4.0], caption="表 2  交付物清单")
    keep_table(doc, t)

    R.para(doc, "上表两项之外的额外产出是代码本身：后端 14 个 Python 文件、前端 12 个源文件，"
                "均已提交到远程仓库，可随时拉取复现。")

    R.h2(doc, "1.4 项目规模")
    t = R.table(doc,
                ["部分", "文件数", "代码行数", "说明"],
                [["后端", "14", "1 485", "模型、鉴权、路由、种子数据"],
                 ["前端", "12", "1 541", "6 个页面 + 6 个公共组件"],
                 ["工具链", "10", "3 666", "绘图、报告生成、数据生成、四项校验"],
                 ["数据库脚本", "4", "772", "建表、演示数据、演示查询、约束演示"],
                 ["文档", "2", "—", "开题报告 28 页、本报告"]],
                [3.2, 2.6, 2.8, 6.0], caption="表 3  代码与文档规模")
    keep_table(doc, t)
    R.para(doc, "代码量不算大，但覆盖了从建库、造数、画图、写文档到跑服务的完整链路，"
                "这也是本项目“文档—脚本—系统”三者能够互相印证的原因。")


# ---------------------------------------------------------------------------
# 第二章 需求与设计回顾
# ---------------------------------------------------------------------------
def ch2(doc: Document) -> None:
    R.h1(doc, "二、需求与设计回顾")

    R.h2(doc, "2.1 角色与业务主线")
    R.table(doc,
            ["角色", "核心诉求", "系统中能做的事"],
            [["家属（role=1）", "随时掌握老人健康与服务进度", "查看绑定老人的档案、体征、体检与工单；预约服务、取消、评价"],
             ["护工（role=2）", "清楚今天该去哪、做什么", "查看本社区工单，接单、开始服务、完成，上报体征"],
             ["社区管理员（role=3）", "掌握全局、处置异常", "建档、派单、处置预警、维护社区网格与服务项目、看统计"]],
            [3.4, 5.2, 6.0], caption="表 4  三类角色与权限边界")

    R.para(doc, "业务主线可以概括为一条链：老人建档后由家属绑定，日常体征通过设备或人工上报；"
                "体征越过阈值即生成分级预警，管理员处置预警时可转为上门工单；工单由护工接单执行，"
                "完成后家属评价，评价回写护工均分；所有过程数据汇入社区维度的统计看板。")

    R.h2(doc, "2.2 功能模块")
    R.table(doc,
            ["模块", "主要功能", "对应页面"],
            [["老人档案", "列表检索、建档、变更、家属绑定、体检记录", "老人档案 / 详情"],
             ["健康监测", "体征录入、趋势曲线、最近体征", "老人详情·体征趋势"],
             ["预警处置", "阈值判定、分级、处置、关闭", "健康预警"],
             ["服务工单", "预约、接单、开始、完成、评价、取消、派单", "服务工单"],
             ["统计报表", "社区聚合、工单状态分布、7 天异常趋势", "总览看板"],
             ["系统管理", "用户、社区网格、服务项目维护", "系统管理"],
             ["身份认证", "登录、JWT 鉴权、角色与数据范围隔离", "登录页"]],
            [3.2, 7.6, 3.8], caption="表 5  功能模块划分")

    R.h2(doc, "2.3 数据库设计")
    R.para(doc, "数据是这套系统的地基。本节按“概念设计—逻辑设计—完整性约束”三段展开：先用 E-R 图把业务关系画清楚，"
                "再落成 10 张表，最后用约束与索引把规则钉在库里。这一段定下来之后，后面的每个接口都只是“按表取数、按规则写表”。")

    R.h3(doc, "2.3.1 概念设计：全局 E-R 图")
    R.para(doc, "全局 E-R 图（图 1）省略属性，只保留 9 个实体与 9 个联系，用来交代实体之间的基数：社区对用户、"
                "对老人都是 1:N；用户与老人是多对多的“绑定”；老人对健康记录、体检记录、服务工单各是一个 1:N；"
                "健康记录对预警是 1:N；护工对工单是 1:N；工单对服务项目是 N:1。")
    figure_file(doc, DOCS / "04-全局E-R图.png", "图 1  全局 E-R 图：9 个实体与 9 个联系", 14.6)
    R.para(doc, "图中“绑定”是多对多联系，逻辑设计时必须拆成中间表；这一点在 2.3.3 说明。")

    R.h3(doc, "2.3.2 核心模块 E-R 图")
    R.para(doc, "全局图回答“谁和谁有关系”，却回答不了“一张工单里到底存了什么”。图 2 沿工单主线展开 4 个实体并画出属性："
                "老人下达工单、护工接单、工单包含服务项目，三个联系全部在 service_order 上汇合。"
                "这样一眼能看出外键落在哪张表——elderly_id、worker_id、item_id 同时出现在工单表，"
                "其中 worker_id 允许为空，正是“待接单”这一状态的表达。")
    figure_file(doc, DOCS / "05-核心模块E-R图.png", "图 2  核心模块 E-R 图：工单主线的 4 个实体与属性", 14.6)

    R.h3(doc, "2.3.3 逻辑设计：从 E-R 图到 10 张表")
    R.para(doc, "转换按三条规则进行：实体直接成表；1:N 联系在 N 端加外键；M:N 联系拆成中间表。"
                "“绑定”因此拆成 family_bind，除两个外键外还记录关系（父子、亲属、邻里）与是否主要联系人，"
                "并对 (elderly_id, user_id) 加唯一键，防止同一个人被重复绑定到同一位老人。")
    R.table(doc,
            ["表名", "说明", "行数", "关键约束"],
            [["community", "社区网格", "4", "community_code 唯一"],
             ["sys_user", "系统用户", "16", "username/phone 唯一，role 1/2/3"],
             ["elderly", "老人档案", "16", "id_card 唯一，care_level CHECK"],
             ["family_bind", "家属绑定", "20", "(elderly_id,user_id) 唯一"],
             ["care_worker", "护工", "6", "phone/cert_no 唯一，avg_score 0~5"],
             ["service_item", "服务项目", "8", "item_name 唯一，price ≥ 0"],
             ["health_record", "体征记录", "118", "CHECK 血压/心率/血氧范围"],
             ["exam_record", "体检记录", "12", "bmi、视力 DECIMAL"],
             ["service_order", "服务工单", "50", "order_no 唯一，status CHECK 0~5"],
             ["alert_record", "预警记录", "31", "record_id 可空，handler_id 外键"]],
            [3.1, 5.4, 1.5, 4.6], caption="表 6  十张表与数据规模")

    R.h3(doc, "2.3.4 完整性约束与索引")
    R.item(doc, "（1）主键与业务编号：", "10 张表都用自增代理键；社区编码、工单号、服务项目名另设唯一键，避免“两个社区同一个编号”。")
    R.item(doc, "（2）外键 13 个：", "所有跨表引用都有外键约束，插入不存在的老人、删除仍被引用的社区都会被数据库直接拒绝。")
    R.item(doc, "（3）CHECK 12 个：", "状态、性别、护理等级、评级与数值区间（血压 40~300、心率 20~250、血氧 50~100）都在库层校验，不依赖前端。")
    R.item(doc, "（4）索引贴合查询：", "(elderly_id, measure_time) 支撑体征曲线，(worker_id, status) 支撑护工待办，避免全表扫描。")
    R.item(doc, "（5）视图 v_elderly_latest_health：", "把“每位老人最新一次体征”封装成视图，看板与列表页直接查，不必在应用层写窗口函数。")

    R.h2(doc, "2.4 关键设计决策")
    R.item(doc, "（1）以老人为中心组织数据：", "所有业务表最终都指向 elderly，统计与权限都以老人为最小单位展开。")
    R.item(doc, "（2）家属关系拆表：", "family_bind 承担多对多，并区分主要联系人与次要联系人，避免在 elderly 里堆家属字段。")
    R.item(doc, "（3）预警与体征解耦：", "预警表保留 record_id 外键以便追溯，同时允许为空，覆盖设备类预警。")
    R.item(doc, "（4）状态与规则前置到数据库：", "工单 0~5、预警 0~2 用整数编码，配 CHECK 约束与默认值，非法状态在写入时就失败，而不是等到界面报错。")


# ---------------------------------------------------------------------------
# 第三章 系统实现
# ---------------------------------------------------------------------------
def ch3(doc: Document) -> None:
    R.h1(doc, "三、系统实现")

    R.h2(doc, "3.1 技术栈")
    R.table(doc,
            ["层次", "技术", "版本", "用途"],
            [["运行时", "Python", "3.13.12", "后端与工具链"],
             ["Web 框架", "FastAPI", "0.115.14", "REST 接口、自动文档"],
             ["ASGI 服务器", "uvicorn", "0.35.0", "单进程托管 API 与静态页"],
             ["ORM", "SQLAlchemy", "2.0.41", "模型映射、会话管理"],
             ["驱动", "PyMySQL", "1.1.1", "MySQL 连接（+cryptography 50.0.2）"],
             ["鉴权", "PyJWT / bcrypt", "2.10.1 / 4.3.0", "令牌签发与密码摘要"],
             ["数据库", "MySQL", "8.4.8", "业务数据存储"],
             ["前端", "React", "18.3.1", "组件化界面"],
             ["构建", "Vite", "5.4.21", "开发服务器与打包"],
             ["路由/请求", "react-router-dom / axios", "6.30.6 / 1.20.0", "页面路由与接口调用"],
             ["运行环境", "Node.js", "22.14.0", "前端构建"]],
            [2.8, 4.6, 3.4, 3.8], caption="表 7  技术栈与版本")

    R.h2(doc, "3.2 目录结构")
    code_block(doc,
               "system/\n"
               "├─ backend/\n"
               "│   ├─ app/\n"
               "│   │   ├─ models.py        10 个 ORM 模型，与 schema.sql 同名同字段\n"
               "│   │   ├─ schemas.py       入参/出参模型\n"
               "│   │   ├─ security.py      bcrypt 摘要 + JWT 签发与校验\n"
               "│   │   ├─ database.py      引擎、会话、SQLite 兼容\n"
               "│   │   ├─ seed.py          首次启动的最小种子数据\n"
               "│   │   └─ routers/         auth / elderly / orders / alerts / stats\n"
               "│   ├─ requirements.txt\n"
               "│   └─ .env                 数据库连接串（已被 git 忽略）\n"
               "└─ frontend/\n"
               "    ├─ src/pages/            Login / Dashboard / Elderly / Orders / Alerts / Admin\n"
               "    ├─ src/ui.jsx            Badge / StatCard / Donut / TrendChart / Modal / Toast\n"
               "    └─ dist/                 构建产物，由后端直接托管")

    R.h2(doc, "3.3 接口清单")
    t = R.table(doc,
                ["方法", "路径", "说明", "权限"],
                [["POST", "/api/auth/login", "登录，返回 token 与用户信息", "公开"],
                 ["GET", "/api/auth/me", "当前用户", "登录"],
                 ["GET", "/api/elderly", "老人列表（含最近体征）", "按角色过滤"],
                 ["GET", "/api/elderly/{eid}", "档案详情（含绑定、体检）", "按角色过滤"],
                 ["POST", "/api/elderly", "新建档案", "管理员"],
                 ["PUT", "/api/elderly/{eid}", "修改档案", "管理员"],
                 ["GET", "/api/elderly/{eid}/health", "体征历史", "按角色过滤"],
                 ["POST", "/api/health", "录入体征并自动判警", "管理员/护工/家属"],
                 ["GET", "/api/orders", "工单列表（按状态过滤）", "按角色过滤"],
                 ["POST", "/api/orders", "预约下单", "家属/管理员"],
                 ["POST", "/api/orders/{oid}/{动作}", "动作取 accept/start/complete/rate/cancel，服务层校验状态", "按角色"],
                 ["GET", "/api/alerts", "预警列表（按状态过滤）", "管理员/相关角色"],
                 ["POST", "/api/alerts/{aid}/handle", "处置预警", "管理员"],
                 ["GET", "/api/stats/overview", "看板聚合数据", "管理员"],
                 ["GET", "/api/users", "用户列表", "管理员"],
                 ["POST", "/api/items", "新增服务项目", "管理员"]],
                [1.5, 5.4, 5.6, 2.1], caption="表 8  主要接口（16 类，工单动作合并计 5 个）")
    keep_table(doc, t)

    R.h2(doc, "3.4 前端页面")
    t = R.table(doc,
                ["路由", "页面", "主要内容"],
                [["/login", "登录", "账号密码 + 三个演示身份快切"],
                 ["/", "总览看板", "4 张指标卡、社区聚合表、工单环形图、7 天异常折线、待处置预警"],
                 ["/elderly", "老人档案", "检索、社区筛选、列表（含最近体征）"],
                 ["/elderly/:id", "档案详情", "基本信息、体征趋势、最近体征、体检、服务记录、录入体征"],
                 ["/orders", "服务工单", "状态标签页、接单/开始/完成/取消/评价"],
                 ["/alerts", "健康预警", "待处理/处理中/已关闭、处置弹窗"],
                 ["/admin", "系统管理", "用户、社区网格、服务项目"]],
                [3.4, 3.4, 7.8], caption="表 9  前端页面")
    keep_table(doc, t)

    R.h2(doc, "3.5 关键逻辑")
    R.item(doc, "（1）阈值判警：", "录入体征后立即比对规则——收缩压 ≥160 或舒张压 ≥100 判紧急，≥140/90 判一般；"
                                   "心率超出 55~100 判一般；血氧 <90 判紧急、<95 判一般。命中的每一条规则生成一条预警，"
                                   "级别与文案同时写入，前端直接展示。")
    R.item(doc, "（2）工单状态机：", "0 待接单 → 1 已接单 → 2 服务中 → 3 已完成 → 4 已评价，任意未完成状态可转 5 已取消。"
                                     "状态流转集中在服务层校验，禁止跨状态直接改库。")
    R.item(doc, "（3）权限隔离：", "JWT 中只放 user_id，每次请求回库取用户；家属只能看 family_bind 覆盖的老人，"
                                   "护工只能看本社区工单，管理员可看全部但按社区维度统计。")

    R.h2(doc, "3.6 一段关键代码")
    R.para(doc, "判警逻辑集中在 evaluate_health() 一个函数里，录入体征后调用，返回需要生成的预警列表。"
                "这样“阈值”只有一处定义，录入、补录、批量导入走的都是同一套判断。")
    code_block(doc,
               "def evaluate_health(db, elderly, record) -> list[AlertRecord]:\n"
               "    hits = []\n"
               "    if record.systolic and record.diastolic:\n"
               "        if record.systolic >= 160 or record.diastolic >= 100:\n"
               "            hits.append((1, 3, f\"收缩压 {record.systolic}/{record.diastolic} mmHg，达紧急级别\"))\n"
               "        elif record.systolic >= 140 or record.diastolic >= 90:\n"
               "            hits.append((1, 2, f\"收缩压 {record.systolic}/{record.diastolic} mmHg，超过 140/90 阈值\"))\n"
               "    if record.heart_rate and (record.heart_rate > 100 or record.heart_rate < 55):\n"
               "        hits.append((2, 2, f\"心率 {record.heart_rate} 次/分，超出 55~100 范围\"))\n"
               "    if record.spo2:\n"
               "        if record.spo2 < 90:\n"
               "            hits.append((3, 3, f\"血氧 {record.spo2}%，低于 90%，达紧急级别\"))\n"
               "        elif record.spo2 < 95:\n"
               "            hits.append((3, 2, f\"血氧 {record.spo2}%，低于 95% 阈值\"))\n"
               "    return [AlertRecord(elderly_id=elderly.elderly_id, record_id=record.record_id,\n"
               "                         alert_type=t, alert_level=lv, alert_time=record.measure_time,\n"
               "                         content=text, status=0) for t, lv, text in hits]")
    R.para(doc, "hits 里每个元素是“类型、级别、文案”三元组，类型 1/2/3 分别对应血压、心率、血氧，"
                "与前端筛选标签一一对应。")


# ---------------------------------------------------------------------------
# 第四章 数据准备
# ---------------------------------------------------------------------------
def ch4(doc: Document) -> None:
    R.h1(doc, "四、数据准备")

    R.h2(doc, "4.1 数据规模")
    R.para(doc, "演示数据共 281 行，覆盖 4 个社区、16 位老人、50 张工单与 31 条预警。"
                "其中 15 位老人在册、1 位标记为已故，用于验证列表的状态过滤；工单六个状态全部覆盖，"
                "预警包含三个级别与三种处理状态。")

    R.h2(doc, "4.2 生成方式")
    R.para(doc, "数据不是逐条手写的，而是由 tools/seed_demo.py 生成：脚本内用固定的随机种子构造数据，"
                "先写入 MySQL，再把同一份数据导出为 sql/data.sql。这样库里的数据和交付的脚本永远一致，"
                "换机器只要执行一次脚本就能得到相同规模的演示环境。")
    R.para(doc, "生成规则与业务规则对齐：体征值先按护理等级给出基线，再在指定日期注入异常值；"
                "异常值是否产生预警、产生几条、什么级别，全部走与后端相同的阈值函数，"
                "因此不存在“有异常体征却没有预警”或“预警内容与数值对不上”的情况。")

    R.h2(doc, "4.3 数据分布")
    t = R.table(doc,
                ["维度", "分布"],
                [["工单状态", "待接单 8、已接单 7、服务中 5、已完成 9、已评价 14、已取消 7"],
                 ["预警级别 × 状态", "提醒 1/1/1、一般 4/7/13、紧急 1/1/2（待处理/处理中/已关闭）"],
                 ["体征", "118 条，其中异常 24 条；每人均有近 14 天连续记录"],
                 ["社区覆盖", "阳光 14 单/8 警、幸福里 14/6、康乐 13/10、长青 9/7（在册老人 4/4/4/3）"]],
                [3.4, 11.2], caption="表 10  演示数据分布")
    keep_table(doc, t)

    R.h2(doc, "4.4 数据样例")
    R.para(doc, "下表是从库中直接取出的异常体征，可以看到数值、判定与预警文案是一致的："
                "例如李长海 172/104 触发了紧急预警，吴淑珍 88% 的血氧触发了血氧类紧急预警。")
    t = R.table(doc,
                ["老人", "测量时间", "血压", "心率", "血氧", "判定"],
                [["何桂芳", "2026-11-29 13:45", "148/94", "83", "95%", "血压偏高（一般）"],
                 ["吴淑珍", "2026-11-28 19:45", "141/89", "85", "96%", "血压偏高（一般）"],
                 ["李长海", "2026-11-28 07:15", "172/104", "96", "93%", "血压紧急 + 血氧偏低"],
                 ["唐玉梅", "2026-11-27 19:30", "140/85", "83", "97%", "血压偏高（一般）"],
                 ["吴淑珍", "2026-11-27 07:05", "135/83", "78", "88%", "血氧紧急"]],
                [2.0, 4.2, 2.4, 1.4, 1.6, 3.0], caption="表 11  异常体征样例")
    keep_table(doc, t)

    R.para(doc, "预警表与体征表通过 record_id 关联，因此点击一条预警可以直接回看当时的测量值；"
                "而跌倒、随访超时这类预警没有体征来源，record_id 为空，由 alert_type 区分。")

    R.h2(doc, "4.5 预警样例")
    R.para(doc, "预警按“血压 / 心率 / 血氧 / 设备 / 服务”五类编号，级别 1~3 依次为提醒、一般、紧急。"
                "下表取最近的几条，可以看到体征类预警带具体数值，设备与服务类预警只有描述。")
    t = R.table(doc,
                ["时间", "老人", "类型", "级别", "状态", "内容"],
                [["11-29 13:45", "何桂芳", "血压", "一般", "待处理", "收缩压 148/94 mmHg，超过 140/90 阈值"],
                 ["11-29 13:15", "陈桂英", "服务", "提醒", "待处理", "本周随访电话未接通，建议安排上门确认"],
                 ["11-28 21:15", "高长顺", "服务", "一般", "处理中", "预约的康复训练已超时 30 分钟未签到"],
                 ["11-28 07:15", "李长海", "血压", "紧急", "待处理", "收缩压 172/104 mmHg，达紧急级别"],
                 ["11-27 07:05", "吴淑珍", "血氧", "紧急", "处理中", "血氧 88%，低于 90%，达紧急级别"],
                 ["11-26 21:15", "郑国栋", "设备", "紧急", "已关闭", "智能床垫监测到夜间离床 40 分钟未返回"]],
                [2.2, 1.8, 1.4, 1.4, 1.6, 6.2], caption="表 12  预警样例")
    keep_table(doc, t)
    R.para(doc, "六条预警覆盖了三个级别与三种状态，也覆盖了“有体征依据”和“无体征依据”两种情况，"
                "答辩演示时可以按这条线索讲：数值异常 → 生成预警 → 处置或转工单 → 关闭归档。")


# ---------------------------------------------------------------------------
# 第五章 测试与验收
# ---------------------------------------------------------------------------
def ch5(doc: Document) -> None:
    R.h1(doc, "五、测试与验收")

    R.h2(doc, "5.1 自动校验")
    R.table(doc,
            ["脚本", "检查内容", "结果"],
            [["check_sql.py", "表数量、主键、外键指向、索引、INSERT 列值个数", "10 表 / 13 外键 / 281 行，通过"],
             ["check_docx.py", "开题报告的表格数、图片数、表宽、章节完整性", "19 表 / 7 图，通过"],
             ["check_report.py", "图表编号连续性、正文引用、数字与 SQL 一致性、标点与术语", "0 处不通过"],
             ["run.py", "串联建图、生成报告与四项校验", "6 步全部成功，退出码 0"]],
            [3.2, 8.2, 3.2], caption="表 13  自动校验结果")

    R.h2(doc, "5.2 功能实测")
    R.table(doc,
            ["场景", "操作步骤", "结果"],
            [["登录与鉴权", "admin/123456 登录，取 token 后访问 /api/elderly", "返回 15 条，未带 token 返回 401"],
             ["角色隔离", "用 zhaoming 登录后访问老人列表", "仅返回其绑定的 2 位老人"],
             ["预警闭环", "录入 178/104 的体征", "生成 1 条紧急 + 0 条一般预警，看板待处置数 +1"],
             ["工单流转", "下单 → 接单 → 开始 → 完成 → 评价 5 星", "状态依次 0→1→2→3→4，护工均分被回写"],
             ["统计聚合", "打开看板", "4 个社区的老人数、工单数、金额、预警数与库内一致"],
             ["页面可达", "访问 /、/orders、/elderly/9、/alerts、/admin", "均返回 200，无控制台报错"]],
            [3.0, 7.4, 4.2], caption="表 14  功能实测记录")

    R.h2(doc, "5.3 界面截图")
    R.para(doc, "以下截图取自本机实际运行的系统（1440 像素宽），数据即第四章的演示数据。")
    figure_file(doc, DOCS / "preview-dashboard.png", "图 3  总览看板：社区聚合与预警概览", 14.6)
    figure_file(doc, DOCS / "preview-elderly.png", "图 4  老人档案详情：体征趋势与体检记录", 14.6)
    figure_file(doc, DOCS / "preview-orders.png", "图 5  服务工单：状态筛选与操作按钮", 14.6)
    figure_file(doc, DOCS / "preview-alerts.png", "图 6  健康预警：分级与处置", 14.6)


# ---------------------------------------------------------------------------
# 第六章 运行与部署
# ---------------------------------------------------------------------------
def ch6(doc: Document) -> None:
    R.h1(doc, "六、运行与部署")

    R.h2(doc, "6.1 环境要求")
    R.table(doc,
            ["项", "要求", "本机实测"],
            [["操作系统", "Windows 10/11（脚本为 .bat）", "Windows 11"],
             ["Python", "3.12 及以上", "3.13.12"],
             ["Node.js", "18 及以上（仅前端二次开发需要）", "22.14.0"],
             ["MySQL", "8.0 及以上", "8.4.8"],
             ["磁盘", "约 600 MB（含 .venv 与 node_modules）", "—"]],
            [3.0, 7.4, 4.2], caption="表 15  运行环境")

    R.h2(doc, "6.2 启动与停止")
    R.para(doc, "双击项目根目录的 start.bat，脚本会先检查 .venv 与前端构建产物，再执行数据库自检，"
                "通过后启动 uvicorn 并保留窗口；浏览器打开 http://127.0.0.1:8000 即可。"
                "停止服务双击 stop.bat（按端口找进程后结束），或直接关闭窗口。")
    code_block(doc,
               "start.bat        双击启动（等价于 .venv\\Scripts\\python start.py）\n"
               "stop.bat         停止：netstat 找 8000 端口 PID -> taskkill\n"
               "http://127.0.0.1:8000        系统首页\n"
               "http://127.0.0.1:8000/docs   接口文档（Swagger）")

    R.h2(doc, "6.3 常见问题")
    R.table(doc,
            ["现象", "原因", "处理"],
            [["页面 404 或白屏", "前端未构建，dist 缺失", "cd system/frontend && npm run build"],
             ["接口全部 401", "token 过期或未登录", "重新登录，前端会自动带 token"],
             ["启动报 cryptography 缺失", "MySQL 8 默认认证方式需要该包", "pip install cryptography"],
             ["1045 Access denied", ".env 中的密码不对", "修改 .env 或重置 MySQL 密码"],
             ["端口 8000 被占用", "上一次服务未退出", "运行 stop.bat 后重启"]],
            [4.2, 5.4, 5.0], caption="表 16  常见问题排查")


# ---------------------------------------------------------------------------
# 第七章 问题与解决
# ---------------------------------------------------------------------------
def ch7(doc: Document) -> None:
    R.h1(doc, "七、问题与解决")
    R.para(doc, "开发过程中遇到的问题按“现象—原因—处理”记录如下，其中若干条属于工具链与数据一致性，"
                "对同类项目有参考价值。")
    R.table(doc,
            ["#", "现象", "原因与处理"],
            [["1", "WPS 中页码显示比实际多 1", "COM 读取页脚域得到的是总页数+1，多次复现后确认是读取偏差，"
                                              "改用分页预览核对，文档本身无误"],
             ["2", "改完文件后中文全变乱码", "PowerShell 的 Get-Content/Set-Content 按 GBK 解析 UTF-8 文件；"
                                            "改为用编辑工具或 Python 读写，并统一 UTF-8"],
             ["3", "写入预警时外键失败", "预警需要引用体征记录，而 ORM 不知道这条依赖；改为先批量插入体征并 flush，"
                                        "拿到真实主键后再建预警"],
             ["4", "data.sql 导入后登录失败", "脚本里的 bcrypt 摘要与明文 123456 不匹配；重新生成摘要并固定写入"],
             ["5", "前端 5173 打不开", "Vite 默认只监听 IPv6 的 ::1；配置 host: true 后 127.0.0.1 可访问"],
             ["6", "接口报 cryptography 未安装", "MySQL 8 的 caching_sha2_password 认证依赖该包；安装并写入依赖清单"],
             ["7", "服务过一会儿就断", "后台任务随会话结束被回收；改用 start.bat 以独立窗口启动"],
             ["8", "工单集中在两个社区", "取老人时用了固定步长导致覆盖不全；改为顺序覆盖 15 位老人"],
             ["9", "异常日期没有生成预警", "随机抽样体征日期时漏掉了注入异常的日期；改为强制并入这些日期"],
             ["10", "data.sql 与库内数据不一致", "手工维护两份数据；改为由一个脚本同时写库与导出 SQL"]],
            [1.2, 5.4, 8.0], caption="表 17  典型问题与处理")

    R.h2(doc, "7.2 经验小结")
    R.para(doc, "把上面十条归纳一下，可以落到三点：一是一致性靠脚本、不靠自觉——文档里的数字、SQL 脚本的数据、"
                "跑起来的库，三者只要有一处手改就会漂移，本项目最后把建图、生成文档、生成数据都收敛成脚本；"
                "二是中文环境下工具比想象中脆弱——PowerShell 的默认编码、Vite 的监听地址、MySQL 8 的认证插件，"
                "任何一个都能让“明明写对了却跑不起来”，排查时要先怀疑环境；三是数据要按业务规则生成——"
                "随意编造会出现“有异常没预警”“有预警没依据”的矛盾，让演示数据走一遍真实判定逻辑才经得起追问。")


# ---------------------------------------------------------------------------
# 第八章 总结与展望
# ---------------------------------------------------------------------------
def ch8(doc: Document) -> None:
    R.h1(doc, "八、总结与展望")

    R.h2(doc, "8.1 完成情况")
    R.para(doc, "项目完成了从设计文档到可运行原型的闭环：10 张表的数据库设计、7 张系统图、28 页开题报告，"
                "以及一套覆盖三类角色、五条业务主线的 Web 系统。系统不是演示壳子——登录、鉴权、"
                "权限隔离、阈值判警、工单状态机、评价回写、统计聚合都是真实逻辑，数据来自 MySQL。")
    R.para(doc, "设计层面最大的收获是理解了“约束也是文档”：外键、唯一键、CHECK 与索引不仅保证数据正确，"
                "也把业务规则固化在库里，后写的代码很难绕开。实现层面最大的收获是数据一致性——"
                "同一份数据被文档、SQL 脚本和运行时三处使用，只要有一处手工维护就会漂移，"
                "因此最终把三者收敛到同一个生成脚本。")

    R.h2(doc, "8.2 不足")
    bullets(doc, [
        "列表页没有分页，数据量再大就会变长；目前只有看板做了聚合。",
        "统计口径较简单，只有社区维度的计数与金额，缺少同比、环比与导出。",
        "预警规则写死在代码里，社区医生无法自行调整阈值。",
        "没有单元测试与接口自动化测试，回归依赖手工点击。",
    ])

    R.h2(doc, "8.3 后续可做")
    bullets(doc, [
        "为工单、预警、档案加分页与导出（Excel/PDF）。",
        "把阈值规则抽成配置表，支持按老人或按病种设置个性化阈值。",
        "接入智能手环/血压计数据，把“人工录入”变成“设备上报”。",
        "补一套 pytest 接口测试与前端组件测试，接入 CI。",
        "用 Docker Compose 打包 MySQL + 后端 + 前端，做到一条命令部署。",
    ])

    R.para(doc, "总体而言，本次课程设计在有限时间内做到了“设计可讲、代码可跑、数据可查、问题可复盘”，"
                "达到了预期目标。")


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
def main() -> int:
    doc = Document()
    R.page_setup(doc)
    R.setup_styles(doc)
    R.add_page_number(doc)

    core = doc.core_properties
    core.title = "社区智慧养老服务系统 项目总结报告"
    core.subject = "数据库系统概论课程设计"
    core.author = "课程设计"

    cover(doc)
    doc.add_page_break()
    abstract(doc)

    ch1(doc)
    ch2(doc)
    ch3(doc)
    ch4(doc)
    ch5(doc)
    ch6(doc)
    ch7(doc)
    ch8(doc)

    # 打开文档时提示更新域（页码）
    settings = doc.settings.element
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)

    DOCS.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"已生成 {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
