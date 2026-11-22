# -*- coding: utf-8 -*-
"""初始化数据库并写入演示数据（与 sql/data.sql 对齐）。"""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import func, select

from .database import Base, SessionLocal, engine
from .models import (AlertRecord, CareWorker, Community, Elderly, ExamRecord,
                     FamilyBind, HealthRecord, ServiceItem, ServiceOrder,
                     SysUser)
from .security import hash_password

DEMO_PASSWORD = "123456"


def ensure_seed() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(SysUser)):
            return
        _seed(db)
        db.commit()


def _seed(db) -> None:
    pwd = hash_password(DEMO_PASSWORD)

    db.add_all([
        Community(community_id=1, community_name="阳光社区", community_code="SQ001",
                  grid_no="G-01", address="城东街道阳光路 18 号",
                  manager_name="张建国", manager_phone="13900000001"),
        Community(community_id=2, community_name="幸福里社区", community_code="XF002",
                  grid_no="G-02", address="城西街道幸福里 6 号",
                  manager_name="李红", manager_phone="13900000002"),
        Community(community_id=3, community_name="康乐社区", community_code="KL003",
                  grid_no="G-03", address="城南街道康乐巷 32 号",
                  manager_name="王强", manager_phone="13900000003"),
    ])
    db.flush()

    db.add_all([
        SysUser(user_id=1, username="admin", password=pwd, real_name="张建国",
                phone="13900000001", role=3, community_id=1),
        SysUser(user_id=2, username="zhaoming", password=pwd, real_name="赵明",
                phone="13800000002", role=1, community_id=1),
        SysUser(user_id=3, username="liufang", password=pwd, real_name="刘芳",
                phone="13800000003", role=1, community_id=1),
        SysUser(user_id=4, username="sunqiang", password=pwd, real_name="孙强",
                phone="13800000004", role=1, community_id=2),
        SysUser(user_id=5, username="wangli", password=pwd, real_name="王丽",
                phone="13600000001", role=2, community_id=1),
        SysUser(user_id=6, username="zhangyong", password=pwd, real_name="张勇",
                phone="13600000002", role=2, community_id=1),
        SysUser(user_id=7, username="zhoumin", password=pwd, real_name="周敏",
                phone="13600000003", role=2, community_id=2),
    ])
    db.flush()

    db.add_all([
        Elderly(elderly_id=1, elderly_name="王秀兰", gender=2, birth_date=date(1942, 3, 12),
                id_card="320102194203121234", phone="13700000001", community_id=1,
                address="阳光路 18 号 3 幢 201", care_level=2,
                guardian_name="赵明", guardian_phone="13800000002"),
        Elderly(elderly_id=2, elderly_name="李长海", gender=1, birth_date=date(1938, 8, 5),
                id_card="320102193808051235", phone="13700000002", community_id=1,
                address="阳光路 18 号 5 幢 102", care_level=3,
                guardian_name="刘芳", guardian_phone="13800000003"),
        Elderly(elderly_id=3, elderly_name="陈桂英", gender=2, birth_date=date(1945, 11, 20),
                id_card="320102194511201236", phone="13700000003", community_id=2,
                address="幸福里 6 号 1 幢 401", care_level=1,
                guardian_name="孙强", guardian_phone="13800000004"),
        Elderly(elderly_id=4, elderly_name="周德福", gender=1, birth_date=date(1940, 1, 15),
                id_card="320102194001151237", phone="13700000004", community_id=2,
                address="幸福里 6 号 2 幢 203", care_level=2,
                guardian_name="周敏", guardian_phone="13700000005"),
        Elderly(elderly_id=5, elderly_name="吴淑珍", gender=2, birth_date=date(1936, 6, 30),
                id_card="320102193606301238", phone="13700000005", community_id=3,
                address="康乐巷 32 号 4 幢 101", care_level=3,
                guardian_name="吴刚", guardian_phone="13700000006"),
        Elderly(elderly_id=6, elderly_name="郑国栋", gender=1, birth_date=date(1948, 9, 9),
                id_card="320102194809091239", phone="13700000006", community_id=3,
                address="康乐巷 32 号 6 幢 302", care_level=1,
                guardian_name="郑丽", guardian_phone="13700000007"),
    ])
    db.flush()

    db.add_all([
        FamilyBind(elderly_id=1, user_id=2, relation="儿子", is_primary=1),
        FamilyBind(elderly_id=2, user_id=3, relation="女儿", is_primary=1),
        FamilyBind(elderly_id=3, user_id=4, relation="女婿", is_primary=1),
        FamilyBind(elderly_id=4, user_id=2, relation="侄子", is_primary=0),
    ])

    db.add_all([
        CareWorker(worker_id=1, worker_name="王丽", gender=2, phone="13600000001",
                   cert_no="HL2023001", level=3, community_id=1, avg_score=4.9),
        CareWorker(worker_id=2, worker_name="张勇", gender=1, phone="13600000002",
                   cert_no="HL2023002", level=2, community_id=1, avg_score=4.6),
        CareWorker(worker_id=3, worker_name="周敏", gender=2, phone="13600000003",
                   cert_no="HL2024003", level=2, community_id=2, avg_score=4.8),
    ])

    db.add_all([
        ServiceItem(item_id=1, item_name="助浴服务", price=80.00, duration_min=60,
                    description="上门协助洗浴，含防滑与保暖措施"),
        ServiceItem(item_id=2, item_name="陪诊就医", price=120.00, duration_min=180,
                    description="陪同挂号、就诊、取药并反馈医嘱"),
        ServiceItem(item_id=3, item_name="居家保洁", price=60.00, duration_min=90,
                    description="厨房、卫生间及居室日常清洁"),
        ServiceItem(item_id=4, item_name="康复护理", price=150.00, duration_min=60,
                    description="肢体功能训练与用药提醒"),
        ServiceItem(item_id=5, item_name="代购代办", price=30.00, duration_min=45,
                    description="代购生活物资、代缴水电费"),
        ServiceItem(item_id=6, item_name="夜间陪护", price=200.00, duration_min=480,
                    description="夜间看护，含起夜帮扶与异常呼叫"),
    ])
    db.flush()

    health_rows = [
        HealthRecord(elderly_id=1, measure_time=datetime(2026, 10, 20, 8, 12),
                     systolic=138, diastolic=86, heart_rate=76, blood_sugar=5.6,
                     spo2=97, temperature=36.5, data_source=1, is_abnormal=0),
        HealthRecord(elderly_id=1, measure_time=datetime(2026, 10, 21, 8, 5),
                     systolic=152, diastolic=94, heart_rate=82, blood_sugar=6.1,
                     spo2=96, temperature=36.6, data_source=1, is_abnormal=1),
        HealthRecord(elderly_id=1, measure_time=datetime(2026, 10, 22, 8, 20),
                     systolic=145, diastolic=90, heart_rate=78, blood_sugar=5.9,
                     spo2=97, temperature=36.4, data_source=1, is_abnormal=1),
        HealthRecord(elderly_id=2, measure_time=datetime(2026, 10, 21, 7, 40),
                     systolic=168, diastolic=102, heart_rate=95,
                     spo2=93, temperature=36.8, data_source=2, is_abnormal=1),
        HealthRecord(elderly_id=2, measure_time=datetime(2026, 10, 22, 7, 35),
                     systolic=158, diastolic=96, heart_rate=88,
                     spo2=95, temperature=36.7, data_source=2, is_abnormal=1),
        HealthRecord(elderly_id=3, measure_time=datetime(2026, 10, 22, 9, 0),
                     systolic=126, diastolic=78, heart_rate=70, blood_sugar=5.2,
                     spo2=98, temperature=36.3, data_source=1, is_abnormal=0),
        HealthRecord(elderly_id=4, measure_time=datetime(2026, 10, 22, 7, 50),
                     systolic=142, diastolic=88, heart_rate=80, blood_sugar=6.4,
                     spo2=96, temperature=36.5, data_source=3, is_abnormal=0),
        HealthRecord(elderly_id=5, measure_time=datetime(2026, 10, 21, 6, 55),
                     systolic=118, diastolic=72, heart_rate=66, blood_sugar=5.0,
                     spo2=94, temperature=36.2, data_source=1, is_abnormal=1),
    ]
    db.add_all(health_rows)
    db.flush()          # 先落库拿到真实 record_id，预警才能正确引用

    db.add_all([
        ExamRecord(elderly_id=1, exam_date=date(2026, 6, 15), hospital="市第一人民医院",
                   height=156.0, weight=58.5, bmi=24.0, vision_left=0.6, vision_right=0.5,
                   conclusion="血压偏高，建议低盐饮食并定期监测；轻度白内障",
                   report_file="/files/exam/2026/elderly1.pdf", doctor_name="陈医生"),
        ExamRecord(elderly_id=2, exam_date=date(2026, 6, 16), hospital="市第一人民医院",
                   height=170.0, weight=62.0, bmi=21.5, vision_left=0.4, vision_right=0.3,
                   conclusion="高血压 2 级，心律不齐，建议心内科随访",
                   report_file="/files/exam/2026/elderly2.pdf", doctor_name="陈医生"),
        ExamRecord(elderly_id=3, exam_date=date(2026, 7, 2), hospital="社区卫生服务中心",
                   height=158.0, weight=55.0, bmi=22.0, vision_left=0.8, vision_right=0.8,
                   conclusion="各项指标基本正常，注意补钙",
                   report_file="/files/exam/2026/elderly3.pdf", doctor_name="黄医生"),
    ])

    db.add_all([
        ServiceOrder(order_no="SO20261020001", elderly_id=1, worker_id=1, item_id=1,
                     appointment_time=datetime(2026, 10, 20, 10, 0),
                     service_address="阳光路 18 号 3 幢 201", amount=80.00,
                     status=4, finish_time=datetime(2026, 10, 20, 11, 5), rating=5,
                     remark="服务细致，老人满意"),
        ServiceOrder(order_no="SO20261021001", elderly_id=2, worker_id=2, item_id=2,
                     appointment_time=datetime(2026, 10, 21, 8, 30),
                     service_address="阳光路 18 号 5 幢 102", amount=120.00,
                     status=3, finish_time=datetime(2026, 10, 21, 11, 40),
                     remark="陪诊完成，医嘱已反馈家属"),
        ServiceOrder(order_no="SO20261022001", elderly_id=5, worker_id=None, item_id=4,
                     appointment_time=datetime(2026, 10, 23, 14, 0),
                     service_address="康乐巷 32 号 4 幢 101", amount=150.00,
                     status=0, remark="紧急预警转派单，待护工接单"),
        ServiceOrder(order_no="SO20261022002", elderly_id=3, worker_id=3, item_id=3,
                     appointment_time=datetime(2026, 10, 24, 9, 0),
                     service_address="幸福里 6 号 1 幢 401", amount=60.00,
                     status=1, remark="护工已接单，待上门"),
        ServiceOrder(order_no="SO20261018001", elderly_id=4, worker_id=3, item_id=5,
                     appointment_time=datetime(2026, 10, 18, 15, 0),
                     service_address="幸福里 6 号 2 幢 203", amount=30.00,
                     status=2, remark="代购中"),
        ServiceOrder(order_no="SO20261015001", elderly_id=6, worker_id=None, item_id=6,
                     appointment_time=datetime(2026, 10, 16, 20, 0),
                     service_address="康乐巷 32 号 6 幢 302", amount=200.00,
                     status=5, remark="家属临时取消"),
    ])

    db.add_all([
        AlertRecord(elderly_id=1, record_id=health_rows[1].record_id, alert_type=1, alert_level=2,
                    alert_time=datetime(2026, 10, 21, 8, 6),
                    content="收缩压 152 mmHg，超过 140 阈值", status=2,
                    handler_id=1, handle_time=datetime(2026, 10, 21, 9, 30),
                    handle_remark="已电话通知家属，调整用药并持续监测"),
        AlertRecord(elderly_id=2, record_id=health_rows[3].record_id, alert_type=1, alert_level=3,
                    alert_time=datetime(2026, 10, 21, 7, 41),
                    content="收缩压 168 mmHg、心率 95，达紧急级别", status=2,
                    handler_id=1, handle_time=datetime(2026, 10, 21, 8, 20),
                    handle_remark="已联动社区医生上门，转诊心内科"),
        AlertRecord(elderly_id=5, record_id=health_rows[7].record_id, alert_type=3, alert_level=2,
                    alert_time=datetime(2026, 10, 21, 6, 56),
                    content="血氧 94%，低于 95% 阈值", status=0),
        AlertRecord(elderly_id=4, record_id=None, alert_type=5, alert_level=1,
                    alert_time=datetime(2026, 10, 22, 10, 0),
                    content="工单 SO20261022002 超时未上门", status=1,
                    handler_id=1, handle_time=datetime(2026, 10, 22, 10, 20),
                    handle_remark="已联系护工确认行程"),
    ])
