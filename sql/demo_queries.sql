-- =====================================================================
--  演示查询脚本（只读，不改数据）
--  用法：mysql -u root -p --default-character-set=utf8mb4 elderly_care < demo_queries.sql
--  建议在答辩时逐条执行，每条对应一句讲解词（见 docs/演示与答辩指南.md）
-- =====================================================================
USE elderly_care;

-- ---------------------------------------------------------------------
-- Q1  库里有几张表、各有多少行
-- 讲：10 张表覆盖组织、档案、健康、服务、预警五个域，演示数据规模
-- ---------------------------------------------------------------------
SELECT 'community' AS table_name, COUNT(*) AS rows_cnt FROM community
UNION ALL SELECT 'sys_user', COUNT(*) FROM sys_user
UNION ALL SELECT 'elderly', COUNT(*) FROM elderly
UNION ALL SELECT 'family_bind', COUNT(*) FROM family_bind
UNION ALL SELECT 'health_record', COUNT(*) FROM health_record
UNION ALL SELECT 'exam_record', COUNT(*) FROM exam_record
UNION ALL SELECT 'care_worker', COUNT(*) FROM care_worker
UNION ALL SELECT 'service_item', COUNT(*) FROM service_item
UNION ALL SELECT 'service_order', COUNT(*) FROM service_order
UNION ALL SELECT 'alert_record', COUNT(*) FROM alert_record
ORDER BY table_name;

-- ---------------------------------------------------------------------
-- Q2  老人在册总览 + 最近一次体征（视图 v_elderly_latest_health）
-- 讲：视图把「老人 + 社区 + 最新体征」封装好，家属端首页/管理端看板直接用
-- ---------------------------------------------------------------------
SELECT elderly_id, elderly_name, community_name, measure_time,
       systolic, diastolic, heart_rate, spo2,
       CASE WHEN measure_time IS NULL THEN '无数据'
            WHEN is_abnormal = 1 THEN '异常' ELSE '正常' END AS 状态
FROM v_elderly_latest_health
ORDER BY community_name, elderly_id;

-- ---------------------------------------------------------------------
-- Q3  王秀兰（elderly_id=1）的血压趋势
-- 讲：组合索引 (elderly_id, measure_time) 就是为这条查询建的
-- ---------------------------------------------------------------------
SELECT measure_time AS 测量时间, systolic AS 收缩压, diastolic AS 舒张压,
       heart_rate AS 心率, spo2 AS 血氧, IF(is_abnormal = 1, '异常', '正常') AS 判定
FROM health_record
WHERE elderly_id = 1
ORDER BY measure_time DESC
LIMIT 5;

-- ---------------------------------------------------------------------
-- Q4  预警闭环：哪条体征触发了预警、由谁处理、结果如何
-- 讲：health_record -> alert_record -> sys_user 三段可追溯
-- ---------------------------------------------------------------------
SELECT a.alert_id,
       e.elderly_name AS 老人,
       a.alert_level AS 级别,
       a.alert_time AS 预警时间,
       a.content AS 触发内容,
       h.systolic AS 当时收缩压,
       h.heart_rate AS 当时心率,
       IFNULL(u.real_name, '未指派') AS 处理人,
       CASE a.status WHEN 0 THEN '待处理' WHEN 1 THEN '处理中' ELSE '已关闭' END AS 状态,
       a.handle_remark AS 处置结果
FROM alert_record a
         JOIN elderly e ON e.elderly_id = a.elderly_id
         LEFT JOIN health_record h ON h.record_id = a.record_id
         LEFT JOIN sys_user u ON u.user_id = a.handler_id
ORDER BY a.alert_time;

-- ---------------------------------------------------------------------
-- Q5  工单全链路：老人、护工、服务项目、金额、状态
-- 讲：一张工单把三张主数据表串起来，这是系统的主业务表
-- ---------------------------------------------------------------------
SELECT o.order_no AS 工单号,
       e.elderly_name AS 老人,
       IFNULL(w.worker_name, '（未接单）') AS 护工,
       i.item_name AS 服务项目,
       o.appointment_time AS 预约时间,
       o.amount AS 金额,
       CASE o.status
           WHEN 0 THEN '待接单' WHEN 1 THEN '已接单' WHEN 2 THEN '服务中'
           WHEN 3 THEN '已完成' WHEN 4 THEN '已评价' ELSE '已取消' END AS 状态,
       IFNULL(o.rating, '—') AS 评分
FROM service_order o
         JOIN elderly e ON e.elderly_id = o.elderly_id
         JOIN service_item i ON i.item_id = o.item_id
         LEFT JOIN care_worker w ON w.worker_id = o.worker_id
ORDER BY o.appointment_time;

-- ---------------------------------------------------------------------
-- Q6  护工工作量与评分（分组聚合）
-- 讲：工单表是明细，聚合后才能支撑考核
-- ---------------------------------------------------------------------
SELECT w.worker_name AS 护工,
       w.level AS 等级,
       COUNT(o.order_id) AS 累计接单,
       SUM(CASE WHEN o.status IN (3, 4) THEN 1 ELSE 0 END) AS 已完成,
       IFNULL(ROUND(AVG(o.rating), 2), '—') AS 平均评分,
       w.avg_score AS 档案评分
FROM care_worker w
         LEFT JOIN service_order o ON o.worker_id = w.worker_id
GROUP BY w.worker_id
ORDER BY 已完成 DESC, 累计接单 DESC;

-- ---------------------------------------------------------------------
-- Q7  社区维度统计：老人数、工单数、金额、预警数
-- 讲：这里刻意用相关子查询而不是直接 JOIN 求和——三张表直接 JOIN 会把行乘起来，
--     金额被重复累加，这是「一对多 JOIN 后聚合」的经典坑
-- ---------------------------------------------------------------------
SELECT c.community_name AS 社区,
       (SELECT COUNT(*) FROM elderly e
        WHERE e.community_id = c.community_id) AS 在册老人,
       (SELECT COUNT(*) FROM service_order o
                JOIN elderly e2 ON e2.elderly_id = o.elderly_id
        WHERE e2.community_id = c.community_id) AS 工单数,
       (SELECT IFNULL(SUM(o.amount), 0) FROM service_order o
                JOIN elderly e3 ON e3.elderly_id = o.elderly_id
        WHERE e3.community_id = c.community_id) AS 工单金额,
       (SELECT COUNT(*) FROM alert_record a
                JOIN elderly e4 ON e4.elderly_id = a.elderly_id
        WHERE e4.community_id = c.community_id) AS 预警数
FROM community c
ORDER BY 工单数 DESC;

-- ---------------------------------------------------------------------
-- Q8  索引命中验证：看 key 列是否用到组合索引
-- 讲：这两条正好对应 (elderly_id, measure_time) 与 (worker_id, status)
-- ---------------------------------------------------------------------
EXPLAIN SELECT * FROM health_record
WHERE elderly_id = 1 ORDER BY measure_time DESC LIMIT 5;

EXPLAIN SELECT * FROM service_order
WHERE worker_id = 1 AND status = 1;
