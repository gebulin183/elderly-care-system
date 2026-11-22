-- =====================================================================
--  社区智慧养老服务系统 演示数据
--  依赖 schema.sql，按外键顺序插入
-- =====================================================================
USE elderly_care;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE alert_record;
TRUNCATE TABLE service_order;
TRUNCATE TABLE exam_record;
TRUNCATE TABLE health_record;
TRUNCATE TABLE family_bind;
TRUNCATE TABLE care_worker;
TRUNCATE TABLE service_item;
TRUNCATE TABLE elderly;
TRUNCATE TABLE sys_user;
TRUNCATE TABLE community;
SET FOREIGN_KEY_CHECKS = 1;

-- 社区网格
INSERT INTO community (community_id, community_name, community_code, grid_no, address, manager_name, manager_phone)
VALUES (1, '阳光社区', 'SQ001', 'G-01', '城东街道阳光路 18 号', '张建国', '13900000001'),
       (2, '幸福里社区', 'XF002', 'G-02', '城西街道幸福里 6 号', '李红', '13900000002'),
       (3, '康乐社区', 'KL003', 'G-03', '城南街道康乐巷 32 号', '王强', '13900000003');

-- 系统用户（密码为 BCrypt 摘要示例，明文均为 123456）
INSERT INTO sys_user (user_id, username, password, real_name, phone, role, community_id, status)
VALUES (1, 'admin', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy',
        '张建国', '13900000001', 3, 1, 1),
       (2, 'zhaoming', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy',
        '赵明', '13800000002', 1, 1, 1),
       (3, 'liufang', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy',
        '刘芳', '13800000003', 1, 1, 1),
       (4, 'sunqiang', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy',
        '孙强', '13800000004', 1, 2, 1);

-- 老人档案
INSERT INTO elderly (elderly_id, elderly_name, gender, birth_date, id_card, phone, community_id,
                     address, care_level, guardian_name, guardian_phone, status)
VALUES (1, '王秀兰', 2, '1942-03-12', '320102194203121234', '13700000001', 1, '阳光路 18 号 3 幢 201', 2, '赵明', '13800000002', 1),
       (2, '李长海', 1, '1938-08-05', '320102193808051235', '13700000002', 1, '阳光路 18 号 5 幢 102', 3, '刘芳', '13800000003', 1),
       (3, '陈桂英', 2, '1945-11-20', '320102194511201236', '13700000003', 2, '幸福里 6 号 1 幢 401', 1, '孙强', '13800000004', 1),
       (4, '周德福', 1, '1940-01-15', '320102194001151237', '13700000004', 2, '幸福里 6 号 2 幢 203', 2, '周敏', '13700000005', 1),
       (5, '吴淑珍', 2, '1936-06-30', '320102193606301238', '13700000005', 3, '康乐巷 32 号 4 幢 101', 3, '吴刚', '13700000006', 1),
       (6, '郑国栋', 1, '1948-09-09', '320102194809091239', '13700000006', 3, '康乐巷 32 号 6 幢 302', 1, '郑丽', '13700000007', 1);

-- 家属绑定（多对多拆解表）
INSERT INTO family_bind (elderly_id, user_id, relation, is_primary, status)
VALUES (1, 2, '儿子', 1, 1),
       (2, 3, '女儿', 1, 1),
       (3, 4, '女婿', 1, 1),
       (4, 2, '侄子', 0, 1);

-- 护工
INSERT INTO care_worker (worker_id, worker_name, gender, phone, cert_no, level, community_id, avg_score, status)
VALUES (1, '王丽', 2, '13600000001', 'HL2023001', 3, 1, 4.9, 1),
       (2, '张勇', 1, '13600000002', 'HL2023002', 2, 1, 4.6, 1),
       (3, '周敏', 2, '13600000003', 'HL2024003', 2, 2, 4.8, 1);

-- 服务项目
INSERT INTO service_item (item_id, item_name, price, duration_min, description, status)
VALUES (1, '助浴服务', 80.00, 60, '上门协助洗浴，含防滑与保暖措施', 1),
       (2, '陪诊就医', 120.00, 180, '陪同挂号、就诊、取药并反馈医嘱', 1),
       (3, '居家保洁', 60.00, 90, '厨房、卫生间及居室日常清洁', 1),
       (4, '康复护理', 150.00, 60, '肢体功能训练与用药提醒', 1),
       (5, '代购代办', 30.00, 45, '代购生活物资、代缴水电费', 1),
       (6, '夜间陪护', 200.00, 480, '夜间看护，含起夜帮扶与异常呼叫', 1);

-- 健康监测记录
INSERT INTO health_record (elderly_id, measure_time, systolic, diastolic, heart_rate, blood_sugar,
                           spo2, temperature, data_source, is_abnormal)
VALUES (1, '2026-10-20 08:12:00', 138, 86, 76, 5.6, 97, 36.5, 1, 0),
       (1, '2026-10-21 08:05:00', 152, 94, 82, 6.1, 96, 36.6, 1, 1),
       (1, '2026-10-22 08:20:00', 145, 90, 78, 5.9, 97, 36.4, 1, 1),
       (2, '2026-10-21 07:40:00', 168, 102, 95, NULL, 93, 36.8, 2, 1),
       (2, '2026-10-22 07:35:00', 158, 96, 88, NULL, 95, 36.7, 2, 1),
       (3, '2026-10-22 09:00:00', 126, 78, 70, 5.2, 98, 36.3, 1, 0),
       (4, '2026-10-22 07:50:00', 142, 88, 80, 6.4, 96, 36.5, 3, 0),
       (5, '2026-10-21 06:55:00', 118, 72, 66, 5.0, 94, 36.2, 1, 1);

-- 体检记录
INSERT INTO exam_record (elderly_id, exam_date, hospital, height, weight, bmi, vision_left,
                         vision_right, conclusion, report_file, doctor_name)
VALUES (1, '2026-06-15', '市第一人民医院', 156.0, 58.5, 24.0, 0.6, 0.5,
        '血压偏高，建议低盐饮食并定期监测；轻度白内障', '/files/exam/2026/elderly1.pdf', '陈医生'),
       (2, '2026-06-16', '市第一人民医院', 170.0, 62.0, 21.5, 0.4, 0.3,
        '高血压 2 级，心律不齐，建议心内科随访', '/files/exam/2026/elderly2.pdf', '陈医生'),
       (3, '2026-07-02', '社区卫生服务中心', 158.0, 55.0, 22.0, 0.8, 0.8,
        '各项指标基本正常，注意补钙', '/files/exam/2026/elderly3.pdf', '黄医生');

-- 服务工单
INSERT INTO service_order (order_no, elderly_id, worker_id, item_id, appointment_time,
                           service_address, amount, status, finish_time, rating, remark)
VALUES ('SO20261020001', 1, 1, 1, '2026-10-20 10:00:00', '阳光路 18 号 3 幢 201', 80.00, 4,
        '2026-10-20 11:05:00', 5, '服务细致，老人满意'),
       ('SO20261021001', 2, 2, 2, '2026-10-21 08:30:00', '阳光路 18 号 5 幢 102', 120.00, 3,
        '2026-10-21 11:40:00', NULL, '陪诊完成，医嘱已反馈家属'),
       ('SO20261022001', 5, NULL, 4, '2026-10-23 14:00:00', '康乐巷 32 号 4 幢 101', 150.00, 0,
        NULL, NULL, '紧急预警转派单，待护工接单'),
       ('SO20261022002', 3, 3, 3, '2026-10-24 09:00:00', '幸福里 6 号 1 幢 401', 60.00, 1,
        NULL, NULL, '护工已接单，待上门'),
       ('SO20261018001', 4, 3, 5, '2026-10-18 15:00:00', '幸福里 6 号 2 幢 203', 30.00, 2,
        NULL, NULL, '代购中'),
       ('SO20261015001', 6, NULL, 6, '2026-10-16 20:00:00', '康乐巷 32 号 6 幢 302', 200.00, 5,
        NULL, NULL, '家属临时取消');

-- 预警记录
INSERT INTO alert_record (elderly_id, record_id, alert_type, alert_level, alert_time, content,
                          status, handler_id, handle_time, handle_remark)
VALUES (1, 2, 1, 2, '2026-10-21 08:06:00', '收缩压 152 mmHg，超过 140 阈值', 2, 1,
        '2026-10-21 09:30:00', '已电话通知家属，调整用药并持续监测'),
       (2, 4, 1, 3, '2026-10-21 07:41:00', '收缩压 168 mmHg、心率 95，达紧急级别', 2, 1,
        '2026-10-21 08:20:00', '已联动社区医生上门，转诊心内科'),
       (5, 8, 3, 2, '2026-10-21 06:56:00', '血氧 94%，低于 95% 阈值', 0, NULL, NULL, NULL),
       (4, NULL, 5, 1, '2026-10-22 10:00:00', '工单 SO20261022002 超时未上门', 1, 1,
        '2026-10-22 10:20:00', '已联系护工确认行程');
