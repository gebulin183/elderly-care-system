-- =====================================================================
--  约束演示脚本：每一条都「应该失败」，用来证明约束是真的生效
--  用法：逐条单独执行（不要整体 source，否则报错会中断后续语句）
--  例：mysql -u root -p --default-character-set=utf8mb4 elderly_care \
--          -e "INSERT INTO service_order(...) VALUES(...);"
-- =====================================================================
USE elderly_care;

-- C1  CHECK 约束：工单状态只能是 0~5，这里故意写 9
--     预期：ERROR 3819 (HY000) Check constraint 'ck_order_status' is violated.
INSERT INTO service_order (order_no, elderly_id, item_id, appointment_time, status)
VALUES ('SO-TEST-0001', 1, 1, '2026-11-01 10:00:00', 9);

-- C2  唯一约束：身份证号重复（王秀兰的身份证已存在）
--     预期：ERROR 1062 (23000) Duplicate entry '320102194203121234' for key 'elderly.uk_elderly_id_card'
INSERT INTO elderly (elderly_name, gender, birth_date, id_card, community_id)
VALUES ('测试老人', 1, '1950-01-01', '320102194203121234', 1);

-- C3  非空约束：身份证号必填
--     预期：ERROR 1048 (23000) Column 'id_card' cannot be null
INSERT INTO elderly (elderly_name, gender, birth_date, id_card, community_id)
VALUES ('测试老人', 1, '1950-01-01', NULL, 1);

-- C4  参照完整性：社区下还有老人，禁止删除（ON DELETE RESTRICT）
--     预期：ERROR 1451 (23000) Cannot delete or update a parent row: a foreign key constraint fails
DELETE FROM community WHERE community_id = 1;

-- C5  参照完整性（插入侧）：工单引用一个不存在的老人（elderly_id=999）
--     预期：ERROR 1452 (23000) Cannot add or update a child row: a foreign key constraint fails
INSERT INTO service_order (order_no, elderly_id, item_id, appointment_time)
VALUES ('SO-TEST-0002', 999, 1, '2026-11-01 10:00:00');
