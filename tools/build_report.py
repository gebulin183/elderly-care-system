# -*- coding: utf-8 -*-
"""生成《社区智慧养老服务系统》开题报告（DOCX）。

正文、图、表均由此脚本生成；表结构直接读取 schema.sql，保证脚本与文档一致。
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PNG_DIR = ROOT / "diagrams" / "png"
OUT = ROOT / "docs" / "社区智慧养老服务系统-开题报告.docx"

SONG = "宋体"
HEI = "黑体"
KAI = "楷体"
EN = "Times New Roman"
INK = RGBColor(0x1F, 0x1F, 0x1F)
ACCENT = RGBColor(0x1F, 0x3F, 0x5C)
GRAY = RGBColor(0x59, 0x59, 0x59)

FIG_W = 14.6  # cm，与版心等宽

# ---------------------------------------------------------------------------
# 基础排版工具
# ---------------------------------------------------------------------------


def cn_run(run, font=SONG, size=12, bold=False, color=INK, italic=False):
    run.font.name = EN
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), EN)
    rfonts.set(qn("w:hAnsi"), EN)
    rfonts.set(qn("w:eastAsia"), font)
    return run


def setup_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = EN
    normal.font.size = Pt(12)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, before, after in (("Heading 1", 16, 18, 12),
                                      ("Heading 2", 14, 14, 8),
                                      ("Heading 3", 12, 10, 6)):
        st = doc.styles[name]
        st.font.name = EN
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = ACCENT
        st.font.italic = False
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        rfonts.set(qn("w:ascii"), EN)
        rfonts.set(qn("w:hAnsi"), EN)
        rfonts.set(qn("w:eastAsia"), HEI)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.first_line_indent = Pt(0)


def page_setup(doc: Document):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)
    sec.different_first_page_header_footer = True


def add_page_number(doc: Document):
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cn_run(p.add_run("第 "), size=10.5, color=GRAY)
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    run._r.addnext(fld)
    cn_run(p.add_run(" 页"), size=10.5, color=GRAY)


def add_toc(doc: Document):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    hint = OxmlElement("w:t")
    hint.text = "（打开文档后按 Ctrl+A，再按 F9 可生成/更新目录与页码）"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, sep, hint, end):
        run._r.append(el)
    cn_run(run, size=10.5, color=GRAY)

    # 让 Word 打开文档时自动更新域
    settings = doc.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)


def h1(doc: Document, text: str, page_break: bool = True):
    if page_break:
        doc.add_page_break()
    return doc.add_heading(text, level=1)


def h2(doc: Document, text: str):
    return doc.add_heading(text, level=2)


def h3(doc: Document, text: str):
    return doc.add_heading(text, level=3)


def para(doc: Document, text: str, indent: bool = True, size: float = 12,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after: float = 6,
         color=INK, bold=False, before: float = 0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(before)
    pf.line_spacing = 1.5
    cn_run(p.add_run(text), font=SONG, size=size, color=color, bold=bold)
    return p


def item(doc: Document, head: str, body: str, size: float = 12):
    """带加粗小标题的条目，如：（1）数据孤岛：..."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.first_line_indent = Pt(size * 2)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    cn_run(p.add_run(head), font=SONG, size=size, bold=True)
    cn_run(p.add_run(body), font=SONG, size=size)
    return p


def quote(doc: Document, text: str, size: float = 10.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.74)
    pf.right_indent = Cm(0.4)
    pf.first_line_indent = Pt(0)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.4
    cn_run(p.add_run(text), font=KAI, size=size, color=RGBColor(0x33, 0x33, 0x33))
    return p


def shade(cell, hex_fill: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def cell_text(cell, text: str, bold=False, size=9, align=WD_ALIGN_PARAGRAPH.LEFT,
              color=INK):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.first_line_indent = Pt(0)
    lines = str(text).split("\n")
    for i, ln in enumerate(lines):
        if i:
            p.add_run().add_break()
        cn_run(p.add_run(ln), font=SONG, size=size, bold=bold, color=color)


def table_caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.first_line_indent = Pt(0)
    cn_run(p.add_run(text), font=HEI, size=10.5, color=INK)


def table(doc: Document, headers, rows, widths, caption: str | None = None,
          font_size: float = 9, header_fill: str = "D6E4F0",
          aligns=None, first_col_bold: bool = False):
    if caption:
        table_caption(doc, caption)
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)

    aligns = aligns or [WD_ALIGN_PARAGRAPH.LEFT] * len(headers)
    hdr = tbl.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trPr.append(th)
    for i, htxt in enumerate(headers):
        shade(hdr.cells[i], header_fill)
        cell_text(hdr.cells[i], htxt, bold=True, size=font_size,
                  align=WD_ALIGN_PARAGRAPH.CENTER)

    for row in rows:
        cells = tbl.add_row().cells
        for i, val in enumerate(row):
            cell_text(cells[i], val, size=font_size, align=aligns[i],
                      bold=(first_col_bold and i == 0))

    for r in tbl.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    for i, w in enumerate(widths):
        tbl.columns[i].width = Cm(w)

    # 表后留白
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 0.8
    cn_run(p.add_run(""), size=6)
    return tbl


def figure(doc: Document, filename: str, caption: str, width: float = FIG_W) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run()
    run.add_picture(str(PNG_DIR / filename), width=Cm(width))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    cap.paragraph_format.first_line_indent = Pt(0)
    cn_run(cap.add_run(caption), font=HEI, size=10.5)


# ---------------------------------------------------------------------------
# 封面 / 摘要 / 目录
# ---------------------------------------------------------------------------


def cover(doc: Document):
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cn_run(p.add_run("开 题 报 告"), font=HEI, size=34, bold=True,
           color=ACCENT)

    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    cn_run(p.add_run("社区智慧养老服务系统"), font=HEI, size=24, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cn_run(p.add_run("—— 选题、需求分析与数据库设计"), font=KAI, size=15,
           color=GRAY)

    for _ in range(4):
        doc.add_paragraph()

    info = [("课程名称", "数据库系统概论"),
            ("专业班级", "　　　　　　　　　　　　　"),
            ("学生姓名", "　　　　　　　　　　　　　"),
            ("学　　号", "　　　　　　　　　　　　　"),
            ("指导教师", "　　　　　　　　　　　　　"),
            ("完成日期", "2026 年 10 月")]
    tbl = doc.add_table(rows=len(info), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    for i, (k, v) in enumerate(info):
        row = tbl.rows[i]
        row.cells[0].width = Cm(4.2)
        row.cells[1].width = Cm(8.6)
        c0 = row.cells[0]
        c0.text = ""
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p0.paragraph_format.space_before = Pt(8)
        p0.paragraph_format.space_after = Pt(8)
        cn_run(p0.add_run(k + "："), font=HEI, size=12)
        c1 = row.cells[1]
        c1.text = ""
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(8)
        p1.paragraph_format.space_after = Pt(8)
        cn_run(p1.add_run(v), font=SONG, size=12)
        # 下划线（仅值列）
        tcPr = c1._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "8")
        bottom.set(qn("w:color"), "808080")
        borders.append(bottom)
        tcPr.append(borders)


def abstract(doc: Document):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(18)
    cn_run(p.add_run("摘　要"), font=HEI, size=16, bold=True, color=ACCENT)

    para(doc, "社区居家养老是我国养老服务的主体形态，但社区层面的信息化支撑普遍薄弱："
              "老人档案散落在纸质台账与表格文件中，健康数据依赖子女询问和年度体检，"
              "服务预约靠电话与熟人介绍，服务过程缺乏可追溯的工单载体。"
              "本文围绕上述问题完成了一个社区智慧养老服务系统的选题论证、需求分析与数据库设计。",
         space_after=8)
    para(doc, "系统面向家属（老人）、护工、社区管理员三类角色，围绕老人档案、健康监测、"
              "体检报告、服务工单与预警处置五条主线组织功能。其核心机制是：由智能设备或护工采集体征数据，"
              "按可配置阈值判定异常并生成分级预警，经消息通知与派单转化为服务工单，"
              "护工上门处置后回填结果并归档，从而形成“采集—判定—预警—处置—归档”的闭环。",
         space_after=8)
    para(doc, "数据库采用 MySQL 8.4（InnoDB、utf8mb4），设计了社区网格、系统用户、老人档案、"
              "家属绑定、健康监测、体检记录、护工、服务项目、服务工单、预警记录共 10 张表，"
              "覆盖一对多与多对多两类联系，并通过主键、外键、唯一约束、CHECK 约束和组合索引保证数据完整性。"
              "应用层采用 Python 3.13 + FastAPI 提供 RESTful 接口，以 JWT 鉴权、bcrypt 存储口令；"
              "前端采用 React 18 + Vite，前后端分离部署。",
         space_after=8)
    para(doc, "在上述设计的基础上，本文实现了一个可运行的原型系统：覆盖登录鉴权、老人档案、体征录入与分级预警、"
              "服务工单流转与评价、社区统计等主要流程，已在 MySQL 8.4 上完成端到端验证；"
              "同时给出了系统架构图、功能模块图、用例图、全局 E-R 图、核心模块 E-R 图、"
              "工单状态迁移图与预警处置流程图，以及完整的字段级表设计和可直接执行的建表脚本。",
         space_after=14)

    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    cn_run(p.add_run("关键词："), font=HEI, size=12, bold=True)
    cn_run(p.add_run("智慧养老；社区居家养老；需求分析；用例图；E-R 模型；数据库设计；FastAPI"),
           font=SONG, size=12)


def toc(doc: Document):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(14)
    cn_run(p.add_run("目　录"), font=HEI, size=16, bold=True, color=ACCENT)
    add_toc(doc)


# ---------------------------------------------------------------------------
# 第 1 章 选题
# ---------------------------------------------------------------------------


def chapter1(doc: Document):
    h1(doc, "1  选题")
    h2(doc, "1.1  选题背景")
    para(doc, "我国已进入中度老龄化社会。据国家统计局公开数据，60 岁及以上人口规模已接近 3 亿，"
              "占总人口比重超过 20%，其中失能、半失能老人约 4000 万。与老龄化同步发生的是家庭结构的变化："
              "子女外出务工、独居与空巢老人比例上升，传统的“养儿防老”模式在时空上都难以完全覆盖日常照护需求。"
              "在这一背景下，国家提出构建“居家为基础、社区为依托、机构为补充、医养相结合”的养老服务体系，"
              "业内常说的“9073”格局（约 90% 居家、7% 社区、3% 机构）也说明：绝大多数老人的晚年生活发生在社区与家庭之中。")
    para(doc, "社区因此成为养老服务最前端的组织者：它既掌握老人的基本信息与家庭情况，"
              "又承接政府购买服务、组织护工上门、协调社区卫生服务站。但社区目前的信息化手段相当有限——"
              "多数社区仍以纸质台账、Excel 表格和微信群完成档案登记、健康随访与服务派单，"
              "数据无法沉淀，过程无法追溯，异常无法预警。这正是本选题的出发点。")

    h2(doc, "1.2  选题定义与研究范围")
    para(doc, "本选题设计一个面向城市社区、以居家老人为服务对象的智慧养老服务系统。"
              "它不替代医疗机构，也不做养老机构的床位管理，而是承担三件事：")
    item(doc, "（1）把数据沉淀下来。", "将老人的静态档案（基本信息、护理等级、家属关系）与动态体征"
                                       "（血压、心率、血糖、血氧、体温）以及体检结论统一入库，形成可查询、可对比的时间序列。")
    item(doc, "（2）把异常识别出来。", "依据可配置的阈值规则对体征数据自动判定，生成分级预警，"
                                       "并推送给家属与社区管理员，避免“异常发生了但没人知道”。")
    item(doc, "（3）把服务固化下来。", "把“谁、在什么时间、为哪位老人、做了什么、结果如何”记录为服务工单，"
                                       "并支持家属评价，使服务过程可考核、责任可追溯。")
    para(doc, "系统边界界定如下：不涉及医疗诊断与处方，不实现支付清结算（仅记录订单金额），"
              "不开发硬件固件（通过接口对接智能手环、血压计等设备），"
              "不覆盖机构养老的床位、餐饮、护理排班等业务。")

    h2(doc, "1.3  选题意义")
    para(doc, "从管理角度看，系统把社区养老服务的“人、事、数据”纳入同一套台账，"
              "使街道与民政部门能够按社区、按护理等级、按服务类型进行统计与考核。")
    para(doc, "从技术角度看，本选题是一个典型的多实体、多角色、带状态流转的信息系统："
              "既要处理档案类的主数据，又要处理体征类的高频时序数据，还要处理工单类的流程数据，"
              "对数据库设计中的实体识别、联系判定、范式权衡与完整性约束提出了完整的要求。")
    para(doc, "从社会价值看，系统把“发现异常”的时间从“下次随访”提前到“数据越界的当下”，"
              "对独居、失能老人具有直接的现实意义。")


# ---------------------------------------------------------------------------
# 第 2 章 背景与问题
# ---------------------------------------------------------------------------


def chapter2(doc: Document):
    h1(doc, "2  选题的背景（问题分析）")

    h2(doc, "2.1  现实背景")
    para(doc, "社区养老服务的日常工作大致由四类事务构成：建档与随访、健康监测、服务派单、应急处置。"
              "这四类事务在多数社区仍以人工方式运转，且彼此割裂：档案在纸质本上，健康数据在体检报告里，"
              "派单靠电话和微信群，应急处置靠逐级上报。信息在不同环节之间反复誊抄，"
              "既增加了工作量，也使数据在传递中失真。")
    para(doc, "与此同时，独居与空巢老人的安全风险具有“低频高危”的特征：平时一切正常，"
              "一旦发生跌倒、血压骤升或血氧下降，能否在黄金时间内被发现，几乎完全取决于是否恰好有人在场。"
              "这类风险无法靠增加人力巡访频率来根治，只能靠持续的数据采集与自动判定来兜底。")

    h2(doc, "2.2  现状与痛点")
    para(doc, "通过对社区养老服务的典型业务流程进行梳理，可以把现有做法的问题归纳为表 1。")
    table(doc,
          ["业务环节", "现有做法", "存在的问题", "造成的后果"],
          [["档案管理", "纸质台账、Excel 表格", "信息分散在各人手中，更新滞后，跨社区无法共享", "重复登记、数据打架，统计口径不一"],
           ["健康监测", "子女电话询问、年度体检", "数据不成序列，异常只能靠“碰巧发现”", "慢病失控、急症延误"],
           ["服务预约", "电话联系社区、熟人介绍", "无统一入口，价格与服务内容不透明", "供需匹配效率低，家属不信任"],
           ["服务过程", "口头交代、事后反馈", "无工单、无记录、无评价", "服务质量难考核，纠纷无凭证"],
           ["应急处置", "逐级上报、电话通知", "响应链路长，处置过程无留痕", "错过最佳处置时间，事后难复盘"]],
          widths=[2.4, 3.6, 4.6, 4.0],
          caption="表 1  社区养老服务现状痛点分析",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])

    h2(doc, "2.3  核心问题归纳")
    item(doc, "（1）数据孤岛导致档案失真。",
         "老人的基本信息、护理等级、家属联系方式、既往病史分散在社区、卫生服务站、家属三方，"
         "没有统一的标识与更新机制。一旦老人搬迁或家属变更，档案往往长期不更新，"
         "导致上门服务找错地址、紧急联系人打不通。")
    item(doc, "（2）健康风险发现滞后，缺少“阈值—预警—处置”的闭环。",
         "现有系统大多只做数据展示（把血压值画成曲线），却不回答“谁该在什么时候做什么”。"
         "数据越界后没有生成预警，预警生成后没有责任人，处置完成后没有归档，闭环不成立。")
    item(doc, "（3）服务供给缺少可追踪的工单载体。",
         "服务以口头约定为主，既无法统计服务量，也无法在发生纠纷时还原事实。"
         "对护工而言，缺少可积累的服务记录与评分；对家属而言，缺少可预期的服务过程。")

    h2(doc, "2.4  同类系统的不足")
    para(doc, "市面上的养老信息化产品大致分为两类：一类是机构养老管理系统，围绕床位、入住、护理排班展开，"
              "与社区居家场景不匹配；另一类是健康监测类 App，侧重数据采集与展示，"
              "但缺少组织维度（社区、网格、护工）与业务闭环（派单、处置、评价）。"
              "本选题的差异点在于：以社区为组织单元，以工单为业务载体，以预警闭环为核心机制。")


# ---------------------------------------------------------------------------
# 第 3 章 解决思路
# ---------------------------------------------------------------------------


def chapter3(doc: Document):
    h1(doc, "3  解决思路")
    h2(doc, "3.1  总体思路")
    para(doc, "系统采用“一个平台、三类角色、五条主线、一个闭环”的整体思路：")
    para(doc, "一个平台，指同一套数据与服务能力同时支撑家属端、护工端与管理端，避免多头建设；"
              "三类角色，指家属（老人）、护工、社区管理员，权限与可见数据范围按角色与所属社区隔离；"
              "五条主线，指老人档案、健康监测、体检报告、服务工单、预警处置五个业务域；"
              "一个闭环，指“采集—判定—预警—处置—归档”的预警处置链路，这也是系统区别于普通台账系统的关键。")
    para(doc, "在数据层面，上述思路落实为一张以 elderly（老人档案）为中心的关系模型："
              "老人归属社区，家属通过绑定表与老人建立多对多联系，健康与体检数据挂在老人名下，"
              "服务工单同时引用老人、护工与服务项目，预警记录则回指触发它的健康记录。")

    h2(doc, "3.2  技术路线")
    para(doc, "系统采用前后端分离架构：前端负责交互与可视化，后端以 RESTful 接口提供业务能力，"
              "数据层以 MySQL 存储业务数据。考虑到课程设计的可运行性，原型阶段优先实现核心闭环，"
              "缓存与对象存储在设计中预留、暂不启用。具体选型见表 2。")
    table(doc,
          ["层次", "技术 / 组件", "版本", "在系统中的作用"],
          [["表现层", "React 18 + Vite + React Router", "18.x / 5.x", "三端页面、表单与体征趋势图"],
           ["应用层", "Python 3.13 + FastAPI", "3.13 / 0.115", "业务编排、参数校验、认证授权、OpenAPI 文档"],
           ["鉴权", "JWT（HS256）+ bcrypt", "—", "无状态令牌，按角色与所属社区限定数据范围"],
           ["持久层", "SQLAlchemy 2.0 + PyMySQL", "2.0 / 1.1", "对象关系映射、事务与查询构造"],
           ["数据库", "MySQL（InnoDB、utf8mb4）", "8.4", "业务数据持久化，事务与约束保证一致性"],
           ["前端构建", "Node.js + npm", "22.x / 10.x", "依赖管理与静态资源打包"],
           ["运行方式", "uvicorn 托管 API 与前端构建产物", "0.35", "单端口启动，一条命令即可演示"],
           ["扩展（未启用）", "Redis / MinIO / 定时任务", "—", "缓存、报告文件存储、批量补判，列为后续工作"]],
          widths=[2.6, 5.6, 2.0, 4.4],
          caption="表 2  技术选型",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT])
    para(doc, "选择 FastAPI 的理由是：Python 类型注解配合 Pydantic 能把接口契约写清楚，"
              "自动生成的 OpenAPI 文档便于前端并行开发；SQLAlchemy 让同一套模型既能在 MySQL 上运行，"
              "也能在 SQLite 上零配置演示。前端选择 React 与 Vite，是因为组件化适合管理端的表格与表单，"
              "构建速度快，趋势图用轻量 SVG 即可满足体征展示需求。")

    h2(doc, "3.3  系统总体架构")
    para(doc, "系统自下而上分为用户层、接入层、应用层、数据层，并通过外部服务完成短信与微信消息的触达，"
              "总体架构如图 1 所示。")
    figure(doc, "01-系统总体架构图.png", "图 1  系统总体架构图")
    para(doc, "用户层区分三类终端：家属与老人使用 Web 或微信小程序查看健康数据、预约服务；"
              "护工使用移动端 H5 接单、签到与回填；社区管理员使用 Web 后台完成档案审核、派单与预警处置。"
              "接入层由 Nginx 统一承担 HTTPS 卸载、静态资源与接口限流。"
              "应用层按业务域拆分为身份认证、档案、健康、体检、工单、预警、报表七个模块。"
              "数据层以 MySQL 承载结构化数据。")
    para(doc, "需要说明的是，图 1 中的规则引擎与定时任务、消息通知、文件存储、操作日志，"
              "以及 Redis、MinIO 和外部推送，属于设计规划；原型阶段已落地 MySQL、阈值判定与操作留痕，"
              "其余作为后续扩展保留在架构中。")

    h2(doc, "3.4  关键技术点")
    item(doc, "（1）可配置的阈值规则。",
         "预警阈值不写死在代码里，而是按指标（收缩压、舒张压、心率、血氧、体温）配置上下限，"
         "体征入库时即完成判定；生产环境可交给定时任务对遗漏数据批量补判，避免实时计算的压力。")
    item(doc, "（2）预警到工单的转化。",
         "预警记录带有级别（提醒、一般、紧急）与处理状态。紧急预警在通知家属的同时自动生成服务工单并派单，"
         "一般预警由管理员决定是否上门，提醒级只做消息推送。转化关系记录在 service_order 与 alert_record 中，可反向追溯。")
    item(doc, "（3）工单状态机与并发控制。",
         "工单状态限定为待接单、已接单、服务中、已完成、已评价、已取消六种，流转由服务层统一校验，"
         "禁止跨状态直接修改。多个护工同时抢单时，通过数据库行锁（SELECT ... FOR UPDATE）保证同一工单只被接一次。")
    item(doc, "（4）按角色的数据可见范围。",
         "除功能权限外，系统还做数据权限：家属只能看到已绑定老人的数据，护工只能看到本社区的工单，"
         "管理员按所属社区隔离。该规则在持久层统一拼接，避免在每个查询里重复实现。")


# ---------------------------------------------------------------------------
# 第 4 章 需求分析
# ---------------------------------------------------------------------------


def chapter4(doc: Document):
    h1(doc, "4  功能与需求分析")
    h2(doc, "4.1  角色分析")
    para(doc, "系统涉及三类参与者，其职责与权限边界如表 3 所示。")
    table(doc,
          ["角色", "典型用户", "核心职责", "主要权限"],
          [["家属 / 老人", "子女、配偶、老人本人", "关注老人健康状况，发起服务预约，接收预警", "查看本人绑定老人的档案、体征、体检报告；预约与评价服务；接收通知"],
           ["护工", "社区签约护理员", "接单、上门服务、回填体征与处置结果", "查看本社区待接工单；接单与签到；上报体征；完成工单"],
           ["社区管理员", "社区网格员、街道民政专员", "维护档案与网格，派单调度，处置预警，统计上报", "全部档案与工单的查询；用户与社区维护；派单；预警处置；统计报表"]],
          widths=[2.2, 3.4, 4.2, 4.8],
          caption="表 3  角色与职责",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])

    h2(doc, "4.2  功能需求")
    para(doc, "系统功能划分为 7 个模块，模块与功能点如图 2、表 4 所示。")
    figure(doc, "02-系统功能模块图.png", "图 2  系统功能模块图")
    table(doc,
          ["模块", "主要功能点", "说明"],
          [["老人档案管理", "信息录入、家属绑定、变更审核、综合查询", "以身份证号唯一标识老人，家属与老人多对多绑定"],
           ["健康监测预警", "体征采集、阈值配置、预警生成通知、预警处置", "设备、护工、家属三种数据来源，异常自动分级"],
           ["体检报告管理", "体检记录录入、报告上传、历史指标对比", "报告文件存 MinIO，记录存 exam_record"],
           ["服务工单管理", "创建派单、护工接单、服务过程记录、工单结算", "工单是服务过程的唯一载体，状态严格受控"],
           ["服务评价管理", "服务评价、投诉建议、评价统计", "评价回写工单星级，并汇总为护工平均分"],
           ["统计报表", "老人分布、服务量、预警统计", "按社区、护理等级、时间维度聚合"],
           ["系统管理", "用户与角色、社区网格、服务项目维护", "基础数据维护，供其他模块引用"]],
          widths=[3.2, 6.4, 5.0],
          caption="表 4  功能模块清单",
          aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.LEFT])

    h2(doc, "4.3  非功能需求")
    para(doc, "除功能需求外，系统还需满足表 5 所列的非功能要求。")
    table(doc,
          ["类别", "指标 / 要求", "说明"],
          [["性能", "常用查询响应 ≤ 1 s；体征写入 ≥ 200 条/秒", "通过组合索引与分页查询保证；历史体征按月归档"],
           ["可靠性", "核心业务可用性 ≥ 99.5%", "数据库主从备份，关键操作记入操作日志"],
           ["安全性", "密码加盐摘要、传输加密、越权拦截", "BCrypt 存储密码，HTTPS 传输，接口按角色与社区双重校验"],
           ["易用性", "适老化：大字号、少层级、可语音播报", "家属端首页只保留健康卡片与预约入口"],
           ["可维护性", "模块按业务域分包，配置外置", "阈值、服务价格等通过配置表维护，不写死在代码中"],
           ["可扩展性", "预留设备接入接口", "以 data_source 区分设备来源，后续可对接更多硬件"]],
          widths=[2.4, 6.4, 5.8],
          caption="表 5  非功能需求",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.LEFT])

    h2(doc, "4.4  用例分析")
    para(doc, "系统用例图如图 3 所示。图中以实线表示参与者与用例之间的关联，"
              "以虚线箭头表示用例之间的包含（include）与扩展（extend）关系。")
    figure(doc, "03-系统用例图.png", "图 3  系统用例图")
    para(doc, "需要说明两点：其一，所有业务用例都以“身份认证”为前置条件，"
              "为避免十余条包含关系横穿整张图，图中省略了该公共用例，而在图注中说明；"
              "其二，“取消预约”是对“预约服务”的扩展（仅在服务开始前、且工单未被接单时可触发），"
              "“派单调度”是对“预警处置”的扩展（仅在预警需要上门处置时触发），"
              "二者都用 extend 而非 include，以体现“条件发生才执行”的语义。")

    para(doc, "以使用频率最高的“预约服务”为例，其用例描述如表 6 所示。")
    table(doc,
          ["项目", "内容"],
          [["用例名称", "预约服务"],
           ["参与者", "家属（老人）"],
           ["前置条件", "家属已登录并已与目标老人完成绑定；老人状态为“在册”"],
           ["触发条件", "家属在老人详情页点击“预约服务”"],
           ["基本流程", "1. 系统展示上架的服务项目及价格；2. 家属选择项目、预约时间与服务地址；\n"
                        "3. 系统校验时间不得早于当前时间，生成工单号并置状态为“待接单”；\n"
                        "4. 系统向本社区在岗护工推送工单；5. 返回预约成功页并展示工单编号"],
           ["扩展流程", "3a. 时间冲突：提示“该时段已有预约”，允许改选；\n"
                        "5a. 家属在护工接单前取消：工单置为“已取消”，释放派单"],
           ["后置条件", "生成一条 status=0 的服务工单；家属可在“我的预约”中查看进度"]],
          widths=[3.0, 11.6],
          caption="表 6  “预约服务”用例描述",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT])


# ---------------------------------------------------------------------------
# 第 5 章 数据设计
# ---------------------------------------------------------------------------


def chapter5(doc: Document, tables):
    h1(doc, "5  数据设计")
    h2(doc, "5.1  概念结构设计")
    para(doc, "在对业务流程抽象后，系统共识别出 9 个实体：社区、系统用户、老人档案、健康记录、"
              "体检记录、护工、服务项目、服务工单、预警记录。实体之间的联系如下：")
    item(doc, "（1）社区与老人、社区与护工均为 1∶N。", "一个社区管辖多位老人、多名护工，"
                                                        "而每位老人、每名护工只归属一个社区。")
    item(doc, "（2）系统用户与老人为 M∶N。", "一位家属可绑定多位老人（如同时照顾父母与岳父母），"
                                             "一位老人也可由多位家属关注；该联系在逻辑设计中拆解为家属绑定表。")
    item(doc, "（3）老人与健康记录、体检记录、服务工单均为 1∶N。", "一位老人可有多条体征记录、多份体检报告、多张工单。")
    item(doc, "（4）护工与服务工单、服务项目与服务工单均为 1∶N。", "一张工单由一名护工承接、对应一个服务项目。")
    item(doc, "（5）健康记录与预警记录为 1∶N（可选）。", "一条异常体征可触发预警，预警也允许由服务超时等非体征事件产生，"
                                                         "因此预警记录对健康记录的外键允许为空。")
    para(doc, "此外，预警记录通过 handler_id 关联系统用户，表示“处理”联系（1∶N）。"
              "为避免一条长连线横穿整张图，全局 E-R 图中未单独绘制该联系，"
              "其外键约束与字段说明见表 17。")

    para(doc, "系统的全局 E-R 图如图 4 所示。为突出实体与联系的结构，图中省略了实体属性，"
              "属性的详细信息在 5.2 节的关系模式与 5.3 节的表结构中给出。")
    figure(doc, "04-全局E-R图.png", "图 4  全局 E-R 图")

    para(doc, "服务工单是整个系统的业务枢纽，图 5 以该模块为核心给出带属性的 E-R 图，"
              "其中实线矩形为实体、菱形为联系、连线两端的 1 与 N 表示联系的类型。")
    figure(doc, "05-核心模块E-R图.png", "图 5  核心模块（服务工单）E-R 图")

    h2(doc, "5.2  关系模式")
    para(doc, "将 E-R 图转换为关系模式，得到如下 10 个关系（family_bind 由“家属—老人”的 "
              "M∶N 联系拆解而来；主键与唯一键单独说明，外键注明引用目标）：")
    rels = [
        "community(community_id, community_name, community_code, grid_no, address, "
        "manager_name, manager_phone, create_time, update_time)——主键 community_id，"
        "community_code 唯一。",
        "sys_user(user_id, username, password, real_name, phone, role, community_id, "
        "status, last_login_time, create_time, update_time)——主键 user_id，"
        "username、phone 唯一，community_id 引用 community。",
        "elderly(elderly_id, elderly_name, gender, birth_date, id_card, phone, "
        "community_id, address, care_level, guardian_name, guardian_phone, status, "
        "create_time, update_time)——主键 elderly_id，id_card 唯一，"
        "community_id 引用 community。",
        "family_bind(bind_id, elderly_id, user_id, relation, is_primary, bind_time, "
        "status)——主键 bind_id，(elderly_id, user_id) 唯一，二者分别引用 elderly 与 sys_user。",
        "health_record(record_id, elderly_id, measure_time, systolic, diastolic, "
        "heart_rate, blood_sugar, spo2, temperature, data_source, is_abnormal, "
        "create_time)——主键 record_id，elderly_id 引用 elderly。",
        "exam_record(exam_id, elderly_id, exam_date, hospital, height, weight, bmi, "
        "vision_left, vision_right, conclusion, report_file, doctor_name, create_time)"
        "——主键 exam_id，elderly_id 引用 elderly。",
        "care_worker(worker_id, worker_name, gender, phone, cert_no, level, "
        "community_id, avg_score, status, create_time, update_time)——主键 worker_id，"
        "phone、cert_no 唯一，community_id 引用 community。",
        "service_item(item_id, item_name, price, duration_min, description, status, "
        "create_time)——主键 item_id，item_name 唯一。",
        "service_order(order_id, order_no, elderly_id, worker_id, item_id, "
        "appointment_time, service_address, amount, status, finish_time, rating, "
        "remark, create_time, update_time)——主键 order_id，order_no 唯一，"
        "elderly_id、worker_id、item_id 分别引用 elderly、care_worker、service_item。",
        "alert_record(alert_id, elderly_id, record_id, alert_type, alert_level, "
        "alert_time, content, status, handler_id, handle_time, handle_remark, "
        "create_time)——主键 alert_id，elderly_id、record_id、handler_id 分别引用 "
        "elderly、health_record、sys_user。",
    ]
    for r in rels:
        para(doc, r, indent=False, size=11, space_after=4)

    h2(doc, "5.3  表结构设计")
    para(doc, "系统共设计 10 张数据表，各表的用途与规模预估见表 7；"
              "字段级设计见表 8 至表 17，其中“约束”列给出主键（PK）、唯一键（UK）、"
              "外键（FK）、非空与默认值等信息。")
    overview = [
        ["community", "社区网格表", "社区、网格与管理员的组织信息", "百级"],
        ["sys_user", "系统用户表", "家属、护工、管理员统一账号与角色", "万级"],
        ["elderly", "老人档案表", "老人基本信息、护理等级与紧急联系人", "万级"],
        ["family_bind", "家属绑定表", "家属与老人的多对多绑定及主要联系人", "万级"],
        ["health_record", "健康监测记录表", "血压、心率、血糖、血氧、体温等体征", "千万级"],
        ["exam_record", "体检记录表", "年度体检结论与报告文件", "十万级"],
        ["care_worker", "护工表", "护工资质、等级、所属社区与评分", "千级"],
        ["service_item", "服务项目表", "服务项目、价格与预计时长", "百级"],
        ["service_order", "服务工单表", "预约、派单、服务与评价的全过程", "百万级"],
        ["alert_record", "预警记录表", "预警类型、级别、处置状态与结果", "百万级"],
    ]
    table(doc, ["表名", "中文名", "主要用途", "规模预估"], overview,
          widths=[3.2, 3.0, 6.6, 1.8],
          caption="表 7  数据库表清单",
          aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                  WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER])

    for i, t in enumerate(tables, start=8):
        rows = [[c["name"], c["type"], c["constraint"] or "—", c["comment"]]
                for c in t["columns"]]
        table(doc,
              ["字段名", "数据类型", "约束", "说明"],
              rows,
              widths=[3.0, 3.6, 3.2, 4.8],
              caption=f"表 {i}  {t['cn']}（{t['name']}）",
              font_size=8.5,
              aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                      WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])
        idx = "；".join(t["indexes"]) if t["indexes"] else "—"
        para(doc, f"索引：{idx}。", indent=False, size=10.5, space_after=10,
             color=GRAY)

    h2(doc, "5.4  完整性约束与索引策略")
    para(doc, "实体完整性：所有表均使用 BIGINT UNSIGNED 自增主键，"
              "避免业务字段作为主键带来的更新传播问题。")
    para(doc, "参照完整性：外键策略按业务语义区分——健康、体检、绑定类数据随老人档案级联删除（ON DELETE CASCADE），"
              "因为老人档案删除后这些数据不再有意义；社区被引用时禁止删除（RESTRICT），防止出现“无归属”的老人；"
              "工单的护工字段在护工离职删除时置空（SET NULL），保留工单历史。")
    para(doc, "用户定义完整性：身份证号、工单号、护理员证号等业务唯一键建立唯一索引；"
              "性别、护理等级、工单状态、评价星级等枚举字段用 CHECK 约束限定取值范围；"
              "约束如 ck_order_status 保证 status 只在 0~5 之间，ck_order_rating 保证评分在 1~5 之间，"
              "避免脏数据绕过应用层直接写入。")
    para(doc, "索引策略：除主键外，按实际查询路径建立组合索引。"
              "health_record 建立 (elderly_id, measure_time) 支持“某老人最近一段时间的体征曲线”，"
              "service_order 建立 (worker_id, status) 支持“护工待办工单”列表，"
              "family_bind 的 (elderly_id, user_id) 既保证不重复绑定，也支撑“某老人的家属”查询。"
              "索引字段均遵循最左前缀原则，避免为低基数字段单独建索引带来的写放大。")


# ---------------------------------------------------------------------------
# 第 6 章 关键流程
# ---------------------------------------------------------------------------


def chapter6(doc: Document):
    h1(doc, "6  关键流程设计")
    h2(doc, "6.1  服务工单状态迁移")
    para(doc, "工单是服务过程的载体，其状态迁移如图 6 所示。")
    figure(doc, "06-服务工单状态迁移图.png", "图 6  服务工单状态迁移图")
    para(doc, "状态字段 status 取值 0~5，依次对应待接单、已接单、服务中、已完成、已评价、已取消。"
              "迁移动词与触发角色一一对应：创建（家属）、接单（护工）、到达签到（护工）、"
              "服务完成（护工）、评价（家属）、取消（家属或系统超时）。"
              "所有迁移由服务层统一校验，前端只负责按状态渲染可用按钮，"
              "即使绕过前端直接调用接口，也会被状态机拒绝，从而保证“已完成”的工单不会被改回“待接单”。")

    h2(doc, "6.2  健康预警处置流程")
    para(doc, "预警处置是系统最具业务特色的流程，完整链路如图 7 所示。")
    figure(doc, "07-预警处置流程图.png", "图 7  健康预警处置流程图", width=12.6)
    para(doc, "流程说明：体征数据入库时即按阈值规则判定，未越界则只保留记录并结束本次判定；"
              "越界则生成预警记录，按偏离程度定为提醒、一般、紧急三级。原型阶段以页面提示与预警列表呈现结果，"
              "生产环境可由定时任务对遗漏数据补判，并接入短信/微信通道通知家属与管理员。"
              "管理员判断是否需要上门：需要则生成服务工单并派单，护工上门处置后回填体征与处理结果；"
              "不需要则电话回访并记录结论。两种路径最终都以“关闭预警、归档处置记录”收尾，"
              "保证每条预警都有闭环，不会长期悬挂。")
    para(doc, "该流程在数据库中的落点是：health_record 记录原始数据，alert_record 记录判定结果与处理过程，"
              "service_order 记录上门服务，三者通过 health_record.record_id 与 alert_record.elderly_id 关联，"
              "可以完整还原“哪条数据触发了哪次预警、哪次预警产生了哪张工单、最后由谁在何时关闭”。")


# ---------------------------------------------------------------------------
# 第 7 章 进度安排（开题报告必备）
# ---------------------------------------------------------------------------


def chapter7_schedule(doc: Document):
    h1(doc, "7  进度安排与预期成果")
    h2(doc, "7.1  进度安排")
    para(doc, "按 12 周安排进度，前 8 周以设计与数据模型为主，后 4 周完成原型开发与材料整理，见表 18。")
    table(doc,
          ["阶段", "时间", "主要任务", "阶段成果"],
          [["一", "第 1~2 周", "现状调研与选题论证", "痛点清单、选题定位（第 1~2 章）"],
           ["二", "第 3~4 周", "角色分析与用例建模", "用例图、用例描述（图 3、表 6）"],
           ["三", "第 5~6 周", "概念结构与逻辑结构设计", "全局/核心 E-R 图、10 个关系模式（图 4~5、5.2 节）"],
           ["四", "第 7~8 周", "物理设计：表、索引与完整性约束", "10 张表设计、schema.sql、演示数据"],
           ["五", "第 9~10 周", "原型系统开发", "FastAPI + React 可运行原型（system/ 目录）"],
           ["六", "第 11~12 周", "联调测试与材料整理", "端到端验证、演示与答辩材料"]],
          widths=[1.4, 2.6, 5.6, 5.0],
          caption="表 18  进度安排",
          aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                  WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT])

    h2(doc, "7.2  预期成果")
    item(doc, "（1）设计文档：", "本开题报告，含 7 张图、18 张表，说明选题、问题、思路、需求与数据设计。")
    item(doc, "（2）数据模型：", "10 张表的 DDL、281 行演示数据、13 个外键与索引策略，可直接执行。")
    item(doc, "（3）可运行原型：", "覆盖三类角色与五条主线，已在 MySQL 8.4 上完成端到端验证。")
    item(doc, "（4）演示材料：", "7 个 drawio 源文件、8 组演示查询、5 条约束演示与答辩指南。")


# ---------------------------------------------------------------------------
# 第 8 章 总结
# ---------------------------------------------------------------------------


def chapter8(doc: Document):
    h1(doc, "8  总结与展望")
    h2(doc, "8.1  完成的工作")
    para(doc, "本文完成了一个社区智慧养老服务系统从选题到数据设计的完整论证："
              "分析了社区居家养老在档案、健康、服务、应急四个环节的痛点，"
              "提出以“预警闭环”为核心、以工单为载体的解决思路，"
              "完成了角色划分、功能模块划分、用例建模与非功能需求定义，"
              "并给出 10 张表的字段级设计、E-R 模型、完整性约束与索引策略，"
              "附带了可直接执行的建表与演示数据脚本。")
    para(doc, "在表达上，全部图形（架构图、功能模块图、用例图、E-R 图、状态图、流程图）均以 drawio 源文件形式提供，"
              "可在 app.diagrams.net 中直接打开并继续编辑；文档中的图片与源文件由同一份布局数据生成，"
              "修改后重新导出即可保持一致。")
    para(doc, "在实现上，基于本文的表结构完成了一个可运行原型：后端 FastAPI 提供 26 个接口，"
              "前端 React 提供 6 个页面，覆盖登录鉴权、档案管理、体征录入与分级预警、"
              "工单创建—接单—服务—完成—评价的状态流转，以及按社区聚合的统计看板。"
              "原型已在本机 MySQL 8.4 上跑通完整流程，验证了表设计、外键约束与状态机的可行性。")

    h2(doc, "8.2  不足与改进方向")
    para(doc, "系统仍有若干不足：其一，体征数据的采集目前依赖护工手工录入，"
              "尚未覆盖跌倒检测、睡眠监测等场景，异常识别的召回率受限于采集频率；"
              "其二，阈值规则采用固定上下限，未考虑个体差异与昼夜波动，"
              "后续可引入基于历史数据的个性化基线；其三，Redis 缓存、MinIO 文件存储与定时补判尚未启用，"
              "预警结果目前只在系统内呈现，尚未接入短信或微信通道。")
    para(doc, "后续可以从三个方向继续完善：接入更多物联网设备并统一设备接入协议；"
              "在预警判定中引入简单的趋势预测（如连续三日收缩压上升）；"
              "把服务工单与政府购买服务的结算流程打通，使系统能直接支撑补贴核算。")


def references(doc: Document):
    h1(doc, "参考文献")
    refs = [
        "[1] 王珊, 萨师煊. 数据库系统概论[M]. 6 版. 北京: 高等教育出版社, 2023.",
        "[2] 国务院. “十四五”国家老龄事业发展和养老服务体系规划[Z]. 2022.",
        "[3] 萨师煊, 王珊. 数据库系统概论习题解析与实验指导[M]. 北京: 高等教育出版社, 2019.",
        "[4] FastAPI. FastAPI Documentation[EB/OL]. https://fastapi.tiangolo.com/, 2024.",
        "[5] Oracle. MySQL 8.4 Reference Manual[EB/OL]. https://dev.mysql.com/doc/refman/8.4/en/, 2024.",
        "[6] OMG. Unified Modeling Language (UML) Specification, Version 2.5.1[Z]. 2017.",
    ]
    for r in refs:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.5
        cn_run(p.add_run(r), font=SONG, size=10.5)
    doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    cn_run(p.add_run("附：本报告的图形源文件位于 diagrams/ 目录（.drawio 可在 app.diagrams.net 打开），"
                     "建表脚本与演示数据位于 sql/ 目录。"), font=KAI, size=10.5, color=GRAY)


# ---------------------------------------------------------------------------
def main():
    tables = spec.load_tables()
    doc = Document()
    setup_styles(doc)
    page_setup(doc)
    add_page_number(doc)

    cover(doc)
    abstract(doc)
    toc(doc)

    chapter1(doc)
    chapter2(doc)
    chapter3(doc)
    chapter4(doc)
    chapter5(doc, tables)
    chapter6(doc)
    chapter7_schedule(doc)
    chapter8(doc)
    references(doc)

    props = doc.core_properties
    props.title = "社区智慧养老服务系统 开题报告"
    props.subject = "数据库系统概论 开题报告"
    props.author = "课程设计"
    props.keywords = "智慧养老;数据库设计;E-R 模型;FastAPI"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT))
    print(f"saved: {OUT}  ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
