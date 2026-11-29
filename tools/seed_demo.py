# -*- coding: utf-8 -*-
"""生成内容完整的演示数据：直接写入 MySQL，并同步导出 sql/data.sql。

特点：
  * 所有主键显式指定，脚本与库内数据一一对应；
  * 随机数固定种子，重复执行结果稳定（日期相对今天浮动）；
  * 体征数据按阈值规则生成，异常记录同时派生预警，保证「数据-预警」自洽。

用法（项目根目录）：
    .venv\\Scripts\\python.exe tools\\seed_demo.py
    .venv\\Scripts\\python.exe tools\\seed_demo.py --dry-run   # 只生成 SQL，不写库
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_SQL = ROOT / "sql" / "data.sql"

# bcrypt("123456") —— 固定盐值摘要，明文统一为 123456
PWD_HASH = "$2a$10$w00IJ1jUYwR7EoMuQ0mUEez9naXnDtJPeHDFd25FbctSZkjYPIrpS"

RNG = random.Random(20261129)
NOW = datetime.now().replace(second=0, microsecond=0)
TODAY = NOW.date()

# --------------------------------------------------------------------------
# 基础字典
# --------------------------------------------------------------------------
COMMUNITIES = [
    # id, 名称, 编码, 网格, 地址, 管理员, 电话
    (1, "阳光社区", "SQ001", "G-01", "城东街道阳光路 18 号", "张建国", "13900000001"),
    (2, "幸福里社区", "XF002", "G-02", "城西街道幸福里 6 号", "李红", "13900000002"),
    (3, "康乐社区", "KL003", "G-03", "城南街道康乐巷 32 号", "王强", "13900000003"),
    (4, "长青社区", "CQ004", "G-04", "城北街道长青苑 9 号", "赵敏", "13900000004"),
]

USERS = [
    # id, 账号, 姓名, 电话, 角色, 社区
    (1, "admin", "张建国", "13900000001", 3, 1),
    (2, "zhangwei", "张伟", "13900000012", 3, 2),
    (3, "zhaoming", "赵明", "13800000002", 1, 1),
    (4, "liufang", "刘芳", "13800000003", 1, 1),
    (5, "sunqiang", "孙强", "13800000004", 1, 2),
    (6, "chenjing", "陈静", "13800000008", 1, 2),
    (7, "yangguang", "杨光", "13800000009", 1, 3),
    (8, "xufeng", "徐峰", "13800000010", 1, 3),
    (9, "hanmei", "韩梅", "13800000011", 1, 4),
    (10, "wangli", "王丽", "13600000001", 2, 1),
    (11, "zhangyong", "张勇", "13600000002", 2, 1),
    (12, "zhoumin", "周敏", "13600000003", 2, 2),
    (13, "liuyang", "刘洋", "13600000004", 2, 3),
    (14, "zhaolei", "赵磊", "13600000005", 2, 3),
    (15, "sunli", "孙丽", "13600000006", 2, 4),
    (16, "wangfang", "王芳", "13800000016", 1, 4),
]

ELDERLY = [
    # id, 姓名, 性别, 生日, 社区, 地址, 护理等级, 联系人, 联系人电话, 状态
    (1, "王秀兰", 2, date(1942, 3, 12), 1, "阳光路 18 号 3 幢 201", 2, "赵明", "13800000002", 1),
    (2, "李长海", 1, date(1938, 8, 5), 1, "阳光路 18 号 5 幢 102", 3, "刘芳", "13800000003", 1),
    (3, "陈桂英", 2, date(1945, 11, 20), 2, "幸福里 6 号 1 幢 401", 1, "孙强", "13800000004", 1),
    (4, "周德福", 1, date(1940, 1, 15), 2, "幸福里 6 号 2 幢 203", 2, "陈静", "13800000008", 1),
    (5, "吴淑珍", 2, date(1936, 6, 30), 3, "康乐巷 32 号 4 幢 101", 3, "杨光", "13800000009", 1),
    (6, "郑国栋", 1, date(1943, 9, 8), 3, "康乐巷 32 号 2 幢 302", 1, "徐峰", "13800000010", 1),
    (7, "马秀英", 2, date(1944, 4, 2), 1, "阳光路 18 号 8 幢 501", 2, "赵明", "13800000002", 1),
    (8, "刘振华", 1, date(1949, 12, 25), 1, "阳光路 18 号 9 幢 103", 1, "刘芳", "13800000003", 1),
    (9, "何桂芳", 2, date(1941, 7, 19), 2, "幸福里 6 号 3 幢 204", 3, "孙强", "13800000004", 1),
    (10, "徐建平", 1, date(1946, 3, 30), 2, "幸福里 6 号 4 幢 302", 2, "陈静", "13800000008", 1),
    (11, "郭淑华", 2, date(1939, 10, 11), 3, "康乐巷 32 号 6 幢 202", 2, "杨光", "13800000009", 1),
    (12, "高长顺", 1, date(1935, 5, 6), 3, "康乐巷 32 号 7 幢 101", 3, "徐峰", "13800000010", 1),
    (13, "林秀云", 2, date(1948, 1, 22), 4, "长青苑 9 号 1 幢 302", 1, "韩梅", "13800000011", 1),
    (14, "罗文斌", 1, date(1942, 11, 3), 4, "长青苑 9 号 2 幢 401", 2, "韩梅", "13800000011", 1),
    (15, "唐玉梅", 2, date(1940, 6, 18), 4, "长青苑 9 号 4 幢 102", 3, "韩梅", "13800000011", 1),
    (16, "冯志强", 1, date(1950, 8, 27), 4, "长青苑 9 号 5 幢 203", 1, "韩梅", "13800000011", 3),
]

WORKERS = [
    # id, 姓名, 性别, 电话, 证书号, 等级, 社区
    (1, "王丽", 2, "13600000001", "HL2023001", 3, 1),
    (2, "张勇", 1, "13600000002", "HL2023002", 2, 1),
    (3, "周敏", 2, "13600000003", "HL2023003", 3, 2),
    (4, "刘洋", 1, "13600000004", "HL2023004", 2, 3),
    (5, "赵磊", 1, "13600000005", "HL2023005", 1, 3),
    (6, "孙丽", 2, "13600000006", "HL2023006", 2, 4),
]

ITEMS = [
    # id, 名称, 单价, 时长, 说明
    (1, "助浴服务", Decimal("80.00"), 60, "协助老人完成洗浴，含防滑与看护"),
    (2, "陪诊就医", Decimal("120.00"), 120, "陪同挂号、检查、取药并记录医嘱"),
    (3, "居家保洁", Decimal("60.00"), 90, "日常保洁、床品更换与垃圾分类"),
    (4, "康复训练", Decimal("150.00"), 60, "肢体功能训练，由持证护工执行"),
    (5, "代购代办", Decimal("30.00"), 45, "代购生活物资、代缴水电费"),
    (6, "夜间陪护", Decimal("200.00"), 480, "夜间值守，含翻身与突发情况处置"),
    (7, "血压血糖检测", Decimal("40.00"), 30, "上门测量并录入健康档案"),
    (8, "心理慰藉", Decimal("70.00"), 60, "陪伴聊天、情绪疏导与活动引导"),
]

# 指定老人、指定几天前的体征记录出现异常值（用于演示分级预警）
SPIKES = {
    1: {9: {"systolic": 162, "diastolic": 96}},
    2: {1: {"systolic": 172, "diastolic": 104, "heart_rate": 96, "spo2": 93}},
    5: {2: {"spo2": 88}},
    7: {4: {"systolic": 142, "diastolic": 88}},
    9: {0: {"systolic": 148, "diastolic": 94}},
    11: {6: {"heart_rate": 52}},
    12: {3: {"heart_rate": 112}},
    15: {5: {"spo2": 93}},
}

ALERT_TAGS = {1: "血压异常", 2: "心率异常", 3: "血氧偏低"}


# --------------------------------------------------------------------------
# 工具函数
# --------------------------------------------------------------------------
def days_ago(n: int) -> date:
    return TODAY - timedelta(days=n)


def at(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, 0)


def evaluate(v: dict) -> list[tuple[int, int, str]]:
    """与 backend/app/routers/elderly.py 的 evaluate_health 规则一致。"""
    hits: list[tuple[int, int, str]] = []
    sys_, dia = v.get("systolic"), v.get("diastolic")
    if sys_ and dia:
        if sys_ >= 160 or dia >= 100:
            hits.append((1, 3, f"收缩压 {sys_}/{dia} mmHg，达紧急级别"))
        elif sys_ >= 140 or dia >= 90:
            hits.append((1, 2, f"收缩压 {sys_}/{dia} mmHg，超过 140/90 阈值"))
    hr = v.get("heart_rate")
    if hr:
        if hr > 100 or hr < 55:
            hits.append((2, 2, f"心率 {hr} 次/分，超出 55~100 区间"))
    spo2 = v.get("spo2")
    if spo2:
        if spo2 < 90:
            hits.append((3, 3, f"血氧 {spo2}%，低于 90%，达紧急级别"))
        elif spo2 < 95:
            hits.append((3, 2, f"血氧 {spo2}%，低于 95% 阈值"))
    return hits


def sql_lit(v) -> str:
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, Decimal):
        return f"{v}"
    if isinstance(v, datetime):
        return "'" + v.strftime("%Y-%m-%d %H:%M:%S") + "'"
    if isinstance(v, date):
        return "'" + v.strftime("%Y-%m-%d") + "'"
    s = str(v).replace("\\", "\\\\").replace("'", "''")
    return "'" + s + "'"


# --------------------------------------------------------------------------
# 数据构造
# --------------------------------------------------------------------------
def build_dataset() -> dict[str, tuple[list[str], list[list]]]:
    d: dict[str, tuple[list[str], list[list]]] = {}

    # 1. 社区
    d["community"] = (
        ["community_id", "community_name", "community_code", "grid_no", "address",
         "manager_name", "manager_phone", "create_time"],
        [[cid, name, code, grid, addr, mgr, tel, at(date(2024, 3, 1), 9)] for
         cid, name, code, grid, addr, mgr, tel in COMMUNITIES],
    )

    # 2. 用户
    user_rows = []
    for uid, uname, real, phone, role, cid in USERS:
        last = at(days_ago(0), 8, 30) if uid in (1, 3, 10) else at(days_ago(RNG.randint(1, 9)), RNG.randint(9, 20))
        user_rows.append([uid, uname, PWD_HASH, real, phone, role, cid, 1, last,
                          at(date(2024, 3, 5), 10)])
    d["sys_user"] = (
        ["user_id", "username", "password", "real_name", "phone", "role",
         "community_id", "status", "last_login_time", "create_time"],
        user_rows,
    )

    # 3. 老人
    elderly_rows = []
    for eid, name, gender, birthday, cid, addr, care, gname, gphone, status in ELDERLY:
        id_card = f"320102{birthday.strftime('%Y%m%d')}{1200 + eid:04d}"
        elderly_rows.append([eid, name, gender, birthday, id_card, f"1370000{eid:04d}",
                             cid, addr, care, gname, gphone, status,
                             at(date(2024, 3, 10) + timedelta(days=eid), 10)])
    d["elderly"] = (
        ["elderly_id", "elderly_name", "gender", "birth_date", "id_card", "phone",
         "community_id", "address", "care_level", "guardian_name", "guardian_phone",
         "status", "create_time"],
        elderly_rows,
    )

    # 4. 家属绑定：每个老人都有一位主要联系人，再补几个次要绑定
    family_by_community = {1: [3, 4], 2: [5, 6], 3: [7, 8], 4: [9, 16]}
    bind_rows = []
    bid = 1
    for eid, name, gender, birthday, cid, addr, care, gname, gphone, status in ELDERLY:
        users = family_by_community[cid]
        main_uid = users[(eid - 1) % len(users)]
        relation = RNG.choice(["儿子", "女儿", "儿媳", "侄子"])
        bind_rows.append([bid, eid, main_uid, relation, 1,
                          at(date(2024, 3, 12) + timedelta(days=eid * 3), 15), 1])
        bid += 1
    for eid, uid, rel in [(1, 4, "女儿"), (3, 6, "儿媳"), (13, 16, "女儿"), (10, 16, "配偶")]:
        bind_rows.append([bid, eid, uid, rel, 0, at(days_ago(30), 11), 1])
        bid += 1
    d["family_bind"] = (
        ["bind_id", "elderly_id", "user_id", "relation", "is_primary", "bind_time", "status"],
        bind_rows,
    )

    # 5. 护工
    d["care_worker"] = (
        ["worker_id", "worker_name", "gender", "phone", "cert_no", "level",
         "community_id", "avg_score", "status", "create_time"],
        [[wid, name, gender, phone, cert, level, cid, Decimal("5.0"), 1,
          at(date(2024, 3, 8), 9)] for wid, name, gender, phone, cert, level, cid in WORKERS],
    )

    # 6. 服务项目
    d["service_item"] = (
        ["item_id", "item_name", "price", "duration_min", "description", "status", "create_time"],
        [[iid, name, price, dur, desc, 1, at(date(2024, 3, 1), 9)]
         for iid, name, price, dur, desc in ITEMS],
    )

    # 7. 体征记录 + 预警
    health_rows: list[list] = []
    alert_rows: list[list] = []
    rid = 1
    aid = 1
    for eid, name, gender, birthday, cid, addr, care, gname, gphone, status in ELDERLY:
        if status != 1:
            continue
        n = 6 + eid % 4
        spike_days = set(SPIKES.get(eid, {}))
        offsets = sorted(set(RNG.sample(range(0, 14), n)) | spike_days, reverse=True)
        for idx, off in enumerate(offsets):
            hour = 7 if idx % 2 == 0 else 19
            if off == 0 and hour >= NOW.hour:
                # 当天的记录不能出现在“现在”之后
                hour = max(6, NOW.hour - 1)
            t = at(days_ago(off), hour, RNG.choice([5, 15, 30, 45]))
            base = {
                "systolic": 116 + care * 7 + RNG.randint(-6, 6),
                "diastolic": 70 + care * 5 + RNG.randint(-5, 5),
                "heart_rate": 66 + care * 4 + RNG.randint(-5, 7),
                "spo2": 98 - (care - 1) + RNG.randint(-1, 1),
                "temperature": round(36.4 + RNG.random() * 0.5, 1),
                "blood_sugar": round(5.0 + care * 0.3 + RNG.uniform(-0.5, 1.2), 1),
            }
            base.update(SPIKES.get(eid, {}).get(off, {}))
            hits = evaluate(base)
            src = RNG.choice([1, 1, 2, 3])
            health_rows.append([rid, eid, t, base["systolic"], base["diastolic"],
                                base["heart_rate"], Decimal(str(base["blood_sugar"])),
                                base["spo2"], Decimal(str(base["temperature"])),
                                src, 1 if hits else 0, t + timedelta(minutes=2)])
            for alert_type, level, content in hits:
                age_days = (NOW - t).total_seconds() / 86400
                st = RNG.choice([2, 2, 2, 1]) if age_days > 2 else 0
                handler = None
                handle_time = None
                remark = None
                if st in (1, 2):
                    handler = 1 if cid in (1, 2) else 2
                    handle_time = t + timedelta(hours=RNG.randint(1, 20))
                    remark = RNG.choice([
                        "已电话联系家属，确认老人按时服药，嘱继续观察",
                        "已派护工上门复核，血压回落至 138/86 mmHg",
                        "家属陪同就医，诊断为轻度异常，已调整用药",
                        "复查血氧 96%，状态平稳，纳入重点随访名单",
                        "已调整饮食与作息建议，家属表示知悉",
                    ])
                alert_rows.append([aid, eid, rid, alert_type, level, t, content, st,
                                   handler, handle_time, remark, t + timedelta(seconds=30)])
                aid += 1
            rid += 1

    # 追加两类与体征无关的预警，覆盖「跌倒」「随访超时」
    for eid, off, atype, level, content, st, remark in [
        (6, 3, 4, 3, "智能床垫监测到夜间离床 40 分钟未返回", 2, "护工上门查看，老人如厕后已回床，无异常"),
        (10, 5, 4, 2, "卫生间红外传感器触发跌倒告警", 2, "已电话核实为误触，老人安好"),
        (12, 1, 5, 2, "预约的康复训练已超时 30 分钟未签到", 1, None),
        (3, 0, 5, 1, "本周随访电话未接通，建议安排上门确认", 0, None),
        (8, 2, 5, 1, "预约的血压检测即将到期，请提醒家属", 2, "已提醒家属，预约改至本周六上午"),
        (14, 4, 4, 1, "夜间离床次数较上周增加 3 次，建议关注", 1, None),
    ]:
        t = at(days_ago(off), 21, 15)
        if t > NOW:
            t = at(days_ago(off), max(6, NOW.hour - 1), 15)
        alert_rows.append([aid, eid, None, atype, level, t, content, st,
                           None if st == 0 else 1,
                           t + timedelta(hours=3) if st == 2 else None,
                           remark, t + timedelta(seconds=20)])
        aid += 1

    d["health_record"] = (
        ["record_id", "elderly_id", "measure_time", "systolic", "diastolic",
         "heart_rate", "blood_sugar", "spo2", "temperature", "data_source",
         "is_abnormal", "create_time"],
        health_rows,
    )

    # 8. 体检记录
    hospitals = ["市第一人民医院体检中心", "社区卫生服务中心", "市中医院体检科"]
    doctors = ["周医生", "陈医生", "李医生", "沈医生"]
    exam_rows = []
    for exam_id, e in enumerate(ELDERLY[:12], start=1):
        eid, name, gender, birthday, cid, addr, care, gname, gphone, status = e
        h = round(155 + RNG.uniform(0, 20), 1)
        w = round(h * h / 10000 * RNG.uniform(20, 27), 1)
        bmi = round(w / (h / 100) ** 2, 1)
        d0 = days_ago(RNG.randint(20, 180))
        concl = RNG.choice([
            "血压偏高，建议规律服药并每周复测；其余指标未见明显异常",
            "轻度骨质疏松，建议补充钙质并适度晒太阳",
            "血糖偏高，建议控制主食摄入，三个月后复查",
            "心电图提示窦性心律，未见明显异常",
            "视力下降明显，建议眼科进一步检查",
        ])
        exam_rows.append([exam_id, eid, d0, RNG.choice(hospitals), Decimal(str(h)),
                          Decimal(str(w)), Decimal(str(bmi)),
                          Decimal(str(round(RNG.uniform(0.4, 1.2), 1))),
                          Decimal(str(round(RNG.uniform(0.4, 1.2), 1))),
                          concl, None, RNG.choice(doctors), at(d0, 16)])
    d["exam_record"] = (
        ["exam_id", "elderly_id", "exam_date", "hospital", "height", "weight", "bmi",
         "vision_left", "vision_right", "conclusion", "report_file", "doctor_name",
         "create_time"],
        exam_rows,
    )

    # 9. 服务工单
    status_plan = [0] * 8 + [1] * 7 + [2] * 5 + [3] * 9 + [4] * 14 + [5] * 7
    RNG.shuffle(status_plan)
    workers_by_c = {}
    for wid, wname, wg, wphone, cert, level, cid in WORKERS:
        workers_by_c.setdefault(cid, []).append(wid)
    order_rows = []
    for i, st in enumerate(status_plan, start=1):
        e = ELDERLY[(i - 1) % 15]  # 依次覆盖 1~15 号老人，跳过第 16 位（已故）
        eid, ename, gender, birthday, cid, addr, care, gname, gphone, _ = e
        item = ITEMS[(i * 5) % len(ITEMS)]
        iid, iname, price, dur, _desc = item
        if st == 0:
            appt = at(TODAY + timedelta(days=RNG.randint(1, 4)), RNG.choice([9, 10, 14, 15]), 0)
            worker = None
            finish = None
            rating = None
            remark = RNG.choice([None, "请提前电话联系", "老人在家，直接上门即可"])
        elif st in (1, 2):
            appt = at(days_ago(RNG.randint(0, 2)), RNG.choice([8, 9, 14]), 30)
            worker = RNG.choice(workers_by_c.get(cid) or [1])
            finish = None
            rating = None
            remark = None
        elif st == 3:
            appt = at(days_ago(RNG.randint(2, 20)), RNG.choice([9, 10, 15]), 0)
            worker = RNG.choice(workers_by_c.get(cid) or [1])
            finish = appt + timedelta(minutes=dur + RNG.randint(-5, 20))
            rating = None
            remark = None
        elif st == 4:
            appt = at(days_ago(RNG.randint(3, 28)), RNG.choice([9, 10, 15]), 0)
            worker = RNG.choice(workers_by_c.get(cid) or [1])
            finish = appt + timedelta(minutes=dur + RNG.randint(-5, 20))
            rating = RNG.choice([3, 4, 4, 5, 5, 5])
            remark = None
        else:
            appt = at(days_ago(RNG.randint(1, 20)), RNG.choice([9, 14]), 0)
            worker = None
            finish = None
            rating = None
            remark = RNG.choice(["家属临时有事，取消本次服务", "老人已住院，暂不需要上门",
                                 "重复下单，已与家属确认取消"])
        order_rows.append([i, f"SO{appt.strftime('%Y%m%d')}{i:04d}", eid, worker, iid,
                           appt, addr, price, st, finish, rating, remark,
                           appt - timedelta(days=1)])
    d["service_order"] = (
        ["order_id", "order_no", "elderly_id", "worker_id", "item_id",
         "appointment_time", "service_address", "amount", "status", "finish_time",
         "rating", "remark", "create_time"],
        order_rows,
    )

    d["alert_record"] = (
        ["alert_id", "elderly_id", "record_id", "alert_type", "alert_level", "alert_time",
         "content", "status", "handler_id", "handle_time", "handle_remark", "create_time"],
        alert_rows,
    )

    # 10. 用真实评价回写护工均分，保证派生数据一致
    scores: dict[int, list[int]] = {}
    for row in order_rows:
        worker_id, rating = row[3], row[10]
        if worker_id and rating:
            scores.setdefault(worker_id, []).append(rating)
    worker_rows = d["care_worker"][1]
    for row in worker_rows:
        wid = row[0]
        vals = scores.get(wid, [5])
        row[7] = Decimal(str(round(sum(vals) / len(vals), 1)))

    return d


# --------------------------------------------------------------------------
# 输出
# --------------------------------------------------------------------------
HEADER = """-- =====================================================================
--  社区智慧养老服务系统 演示数据（由 tools/seed_demo.py 生成，请勿手工修改）
--  依赖 schema.sql，按外键顺序插入；密码明文统一为 123456
--  数据规模：4 社区 / 16 用户 / 16 老人 / 20 绑定 / 6 护工 / 8 服务项
--            体征、体检、工单、预警为近 30 天滚动数据
-- ====================================================================="""


def write_sql(d: dict[str, tuple[list[str], list[list]]]) -> int:
    parts = [HEADER, "", "USE elderly_care;", "", "SET FOREIGN_KEY_CHECKS = 0;"]
    for table in ("alert_record", "service_order", "exam_record", "health_record",
                  "family_bind", "care_worker", "service_item", "elderly",
                  "sys_user", "community"):
        parts.append(f"TRUNCATE TABLE {table};")
    parts += ["SET FOREIGN_KEY_CHECKS = 1;", ""]
    total = 0
    for table, (cols, rows) in d.items():
        total += len(rows)
        parts.append(f"-- {table}：{len(rows)} 行")
        parts.append(f"INSERT INTO {table}\n    ({', '.join(cols)})\nVALUES")
        lines = []
        for row in rows:
            lines.append("    (" + ", ".join(sql_lit(v) for v in row) + ")")
        parts.append(",\n".join(lines) + ";")
        parts.append("")
    parts.append("-- 数据量核对")
    for table in ("community", "sys_user", "elderly", "family_bind", "care_worker",
                  "service_item", "health_record", "exam_record", "service_order",
                  "alert_record"):
        parts.append(f"SELECT '{table}' AS table_name, COUNT(*) AS rows FROM {table};")
    DATA_SQL.write_text("\n".join(parts) + "\n", encoding="utf-8")
    return total


def db_config() -> dict:
    url = None
    env = ROOT / "system" / "backend" / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            if line.strip().startswith("DATABASE_URL="):
                url = line.split("=", 1)[1].strip()
    url = url or os.environ.get("DATABASE_URL") or ""
    if not url.startswith("mysql"):
        sys.exit("未找到 MySQL 连接串（system/backend/.env 的 DATABASE_URL）")
    u = urlparse(url.replace("mysql+pymysql://", "mysql://"))
    return dict(host=u.hostname, port=u.port or 3306, user=u.username,
                password=u.password, database=(u.path or "").lstrip("/"))


def write_db(d: dict[str, tuple[list[str], list[list]]]) -> None:
    import pymysql

    cfg = db_config()
    conn = pymysql.connect(**cfg, charset="utf8mb4")
    try:
        with conn.cursor() as cur:
            cur.execute("SET FOREIGN_KEY_CHECKS = 0")
            for table in ("alert_record", "service_order", "exam_record", "health_record",
                          "family_bind", "care_worker", "service_item", "elderly",
                          "sys_user", "community"):
                cur.execute(f"TRUNCATE TABLE {table}")
            cur.execute("SET FOREIGN_KEY_CHECKS = 1")
            for table, (cols, rows) in d.items():
                sql = (f"INSERT INTO {table} ({', '.join(cols)}) "
                       f"VALUES ({', '.join(['%s'] * len(cols))})")
                cur.executemany(sql, rows)
            conn.commit()
            cur.execute("SELECT COUNT(*) FROM alert_record")
            print(f"  写入完成，alert_record={cur.fetchone()[0]}")
    finally:
        conn.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="只生成 sql/data.sql，不写数据库")
    args = ap.parse_args()

    d = build_dataset()
    print("生成数据：")
    for table, (cols, rows) in d.items():
        print(f"  {table:<14} {len(rows):>4} 行")
    if not args.dry_run:
        write_db(d)
    total = write_sql(d)
    print(f"已写出 {DATA_SQL}（共 {total} 行）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
