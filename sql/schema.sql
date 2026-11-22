-- =====================================================================
--  社区智慧养老服务系统 数据库建表脚本
--  DBMS: MySQL 8.0 / InnoDB / utf8mb4
--  说明: 共 10 张表，覆盖组织、档案、健康、体检、服务、预警六个业务域
--  执行: mysql -u root -p < schema.sql
-- =====================================================================

DROP DATABASE IF EXISTS elderly_care;
CREATE DATABASE elderly_care DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE elderly_care;

-- ---------------------------------------------------------------------
-- 1. 社区网格表 community
-- ---------------------------------------------------------------------
CREATE TABLE community (
    community_id   BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '社区主键',
    community_name VARCHAR(64)     NOT NULL                COMMENT '社区名称',
    community_code VARCHAR(32)     NOT NULL                COMMENT '社区编码',
    grid_no        VARCHAR(32)     NOT NULL                COMMENT '网格编号',
    address        VARCHAR(200)    DEFAULT NULL            COMMENT '社区地址',
    manager_name   VARCHAR(32)     DEFAULT NULL            COMMENT '网格管理员姓名',
    manager_phone  VARCHAR(20)     DEFAULT NULL            COMMENT '管理员联系电话',
    create_time    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (community_id),
    UNIQUE KEY uk_community_code (community_code)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '社区网格表';

-- ---------------------------------------------------------------------
-- 2. 系统用户表 sys_user（家属、护工、社区管理员统一账号）
-- ---------------------------------------------------------------------
CREATE TABLE sys_user (
    user_id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户主键',
    username        VARCHAR(50)     NOT NULL                COMMENT '登录账号',
    password        VARCHAR(100)    NOT NULL                COMMENT '密码（BCrypt 摘要）',
    real_name       VARCHAR(32)     NOT NULL                COMMENT '真实姓名',
    phone           VARCHAR(20)     NOT NULL                COMMENT '手机号',
    role            TINYINT         NOT NULL DEFAULT 1      COMMENT '角色：1家属 2护工 3社区管理员',
    community_id    BIGINT UNSIGNED DEFAULT NULL            COMMENT '所属社区（管理员/护工必填）',
    status          TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1正常 0停用',
    last_login_time DATETIME        DEFAULT NULL            COMMENT '最后登录时间',
    create_time     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (user_id),
    UNIQUE KEY uk_username (username),
    UNIQUE KEY uk_user_phone (phone),
    KEY idx_user_community (community_id),
    CONSTRAINT fk_user_community FOREIGN KEY (community_id)
        REFERENCES community (community_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT ck_user_role CHECK (role IN (1, 2, 3))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '系统用户表';

-- ---------------------------------------------------------------------
-- 3. 老人档案表 elderly
-- ---------------------------------------------------------------------
CREATE TABLE elderly (
    elderly_id     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '老人主键',
    elderly_name   VARCHAR(32)     NOT NULL                COMMENT '姓名',
    gender         TINYINT         NOT NULL DEFAULT 1      COMMENT '性别：1男 2女',
    birth_date     DATE            NOT NULL                COMMENT '出生日期',
    id_card        VARCHAR(18)     NOT NULL                COMMENT '身份证号',
    phone          VARCHAR(20)     DEFAULT NULL            COMMENT '联系电话',
    community_id   BIGINT UNSIGNED NOT NULL                COMMENT '所属社区',
    address        VARCHAR(200)    DEFAULT NULL            COMMENT '居住地址',
    care_level     TINYINT         NOT NULL DEFAULT 1      COMMENT '护理等级：1自理 2半自理 3不能自理',
    guardian_name  VARCHAR(32)     DEFAULT NULL            COMMENT '紧急联系人',
    guardian_phone VARCHAR(20)     DEFAULT NULL            COMMENT '紧急联系电话',
    status         TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1在册 2迁出 3已故',
    create_time    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '建档时间',
    update_time    DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (elderly_id),
    UNIQUE KEY uk_elderly_id_card (id_card),
    KEY idx_elderly_community (community_id),
    KEY idx_elderly_name (elderly_name),
    CONSTRAINT fk_elderly_community FOREIGN KEY (community_id)
        REFERENCES community (community_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_elderly_gender CHECK (gender IN (1, 2)),
    CONSTRAINT ck_elderly_care CHECK (care_level IN (1, 2, 3))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '老人档案表';

-- ---------------------------------------------------------------------
-- 4. 家属绑定表 family_bind（sys_user 与 elderly 的多对多联系）
-- ---------------------------------------------------------------------
CREATE TABLE family_bind (
    bind_id    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '绑定主键',
    elderly_id BIGINT UNSIGNED NOT NULL                COMMENT '老人主键',
    user_id    BIGINT UNSIGNED NOT NULL                COMMENT '家属用户主键',
    relation   VARCHAR(16)     DEFAULT NULL            COMMENT '与老人关系：儿子/女儿/配偶等',
    is_primary TINYINT         NOT NULL DEFAULT 0      COMMENT '是否主要联系人：1是 0否',
    bind_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '绑定时间',
    status     TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1有效 0解绑',
    PRIMARY KEY (bind_id),
    UNIQUE KEY uk_bind_elderly_user (elderly_id, user_id),
    KEY idx_bind_user (user_id),
    CONSTRAINT fk_bind_elderly FOREIGN KEY (elderly_id)
        REFERENCES elderly (elderly_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_bind_user FOREIGN KEY (user_id)
        REFERENCES sys_user (user_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '家属绑定表';

-- ---------------------------------------------------------------------
-- 5. 健康监测记录表 health_record
-- ---------------------------------------------------------------------
CREATE TABLE health_record (
    record_id    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '记录主键',
    elderly_id   BIGINT UNSIGNED NOT NULL                COMMENT '老人主键',
    measure_time DATETIME        NOT NULL                COMMENT '测量时间',
    systolic     SMALLINT        DEFAULT NULL            COMMENT '收缩压 mmHg',
    diastolic    SMALLINT        DEFAULT NULL            COMMENT '舒张压 mmHg',
    heart_rate   SMALLINT        DEFAULT NULL            COMMENT '心率 次/分',
    blood_sugar  DECIMAL(4, 1)   DEFAULT NULL            COMMENT '血糖 mmol/L',
    spo2         TINYINT         DEFAULT NULL            COMMENT '血氧饱和度 %',
    temperature  DECIMAL(3, 1)   DEFAULT NULL            COMMENT '体温 ℃',
    data_source  TINYINT         NOT NULL DEFAULT 1      COMMENT '来源：1智能设备 2护工录入 3家属录入',
    is_abnormal  TINYINT         NOT NULL DEFAULT 0      COMMENT '是否异常：1是 0否',
    create_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '入库时间',
    PRIMARY KEY (record_id),
    KEY idx_health_elderly_time (elderly_id, measure_time),
    KEY idx_health_abnormal (is_abnormal, measure_time),
    CONSTRAINT fk_health_elderly FOREIGN KEY (elderly_id)
        REFERENCES elderly (elderly_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT ck_health_bp CHECK (systolic IS NULL OR systolic BETWEEN 40 AND 300),
    CONSTRAINT ck_health_hr CHECK (heart_rate IS NULL OR heart_rate BETWEEN 20 AND 250),
    CONSTRAINT ck_health_spo2 CHECK (spo2 IS NULL OR spo2 BETWEEN 50 AND 100)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '健康监测记录表';

-- ---------------------------------------------------------------------
-- 6. 体检记录表 exam_record
-- ---------------------------------------------------------------------
CREATE TABLE exam_record (
    exam_id      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '体检主键',
    elderly_id   BIGINT UNSIGNED NOT NULL                COMMENT '老人主键',
    exam_date    DATE            NOT NULL                COMMENT '体检日期',
    hospital     VARCHAR(100)    DEFAULT NULL            COMMENT '体检机构',
    height       DECIMAL(4, 1)   DEFAULT NULL            COMMENT '身高 cm',
    weight       DECIMAL(4, 1)   DEFAULT NULL            COMMENT '体重 kg',
    bmi          DECIMAL(4, 1)   DEFAULT NULL            COMMENT '体质指数',
    vision_left  DECIMAL(3, 1)   DEFAULT NULL            COMMENT '左眼视力',
    vision_right DECIMAL(3, 1)   DEFAULT NULL            COMMENT '右眼视力',
    conclusion   VARCHAR(500)    DEFAULT NULL            COMMENT '总检结论',
    report_file  VARCHAR(255)    DEFAULT NULL            COMMENT '报告文件路径',
    doctor_name  VARCHAR(32)     DEFAULT NULL            COMMENT '主检医生',
    create_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '录入时间',
    PRIMARY KEY (exam_id),
    KEY idx_exam_elderly_date (elderly_id, exam_date),
    CONSTRAINT fk_exam_elderly FOREIGN KEY (elderly_id)
        REFERENCES elderly (elderly_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '体检记录表';

-- ---------------------------------------------------------------------
-- 7. 护工表 care_worker
-- ---------------------------------------------------------------------
CREATE TABLE care_worker (
    worker_id    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '护工主键',
    worker_name  VARCHAR(32)     NOT NULL                COMMENT '姓名',
    gender       TINYINT         NOT NULL DEFAULT 1      COMMENT '性别：1男 2女',
    phone        VARCHAR(20)     NOT NULL                COMMENT '联系电话',
    cert_no      VARCHAR(32)     NOT NULL                COMMENT '护理员证书编号',
    level        TINYINT         NOT NULL DEFAULT 1      COMMENT '等级：1初级 2中级 3高级',
    community_id BIGINT UNSIGNED NOT NULL                COMMENT '所属社区',
    avg_score    DECIMAL(2, 1)   NOT NULL DEFAULT 5.0    COMMENT '平均服务评分(0-5)',
    status       TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1在岗 2休假 3离职',
    create_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (worker_id),
    UNIQUE KEY uk_worker_phone (phone),
    UNIQUE KEY uk_worker_cert (cert_no),
    KEY idx_worker_community (community_id, status),
    CONSTRAINT fk_worker_community FOREIGN KEY (community_id)
        REFERENCES community (community_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_worker_level CHECK (level IN (1, 2, 3)),
    CONSTRAINT ck_worker_score CHECK (avg_score >= 0 AND avg_score <= 5)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '护工表';

-- ---------------------------------------------------------------------
-- 8. 服务项目表 service_item
-- ---------------------------------------------------------------------
CREATE TABLE service_item (
    item_id      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '项目主键',
    item_name    VARCHAR(64)     NOT NULL                COMMENT '项目名称',
    price        DECIMAL(8, 2)   NOT NULL                COMMENT '单价（元）',
    duration_min SMALLINT        NOT NULL DEFAULT 60     COMMENT '预计时长（分钟）',
    description  VARCHAR(255)    DEFAULT NULL            COMMENT '项目说明',
    status       TINYINT         NOT NULL DEFAULT 1      COMMENT '状态：1上架 0下架',
    create_time  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (item_id),
    UNIQUE KEY uk_item_name (item_name),
    CONSTRAINT ck_item_price CHECK (price >= 0)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '服务项目表';

-- ---------------------------------------------------------------------
-- 9. 服务工单表 service_order
-- ---------------------------------------------------------------------
CREATE TABLE service_order (
    order_id         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '工单主键',
    order_no         VARCHAR(32)     NOT NULL                COMMENT '工单编号（业务唯一号）',
    elderly_id       BIGINT UNSIGNED NOT NULL                COMMENT '老人主键',
    worker_id        BIGINT UNSIGNED DEFAULT NULL            COMMENT '接单护工（未接单为空）',
    item_id          BIGINT UNSIGNED NOT NULL                COMMENT '服务项目',
    appointment_time DATETIME        NOT NULL                COMMENT '预约上门时间',
    service_address  VARCHAR(200)    DEFAULT NULL            COMMENT '上门服务地址',
    amount           DECIMAL(8, 2)   NOT NULL DEFAULT 0.00   COMMENT '订单金额（元）',
    status           TINYINT         NOT NULL DEFAULT 0      COMMENT '状态：0待接单 1已接单 2服务中 3已完成 4已评价 5已取消',
    finish_time      DATETIME        DEFAULT NULL            COMMENT '服务完成时间',
    rating           TINYINT         DEFAULT NULL            COMMENT '评价星级 1-5',
    remark           VARCHAR(255)    DEFAULT NULL            COMMENT '备注',
    create_time      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time      DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (order_id),
    UNIQUE KEY uk_order_no (order_no),
    KEY idx_order_elderly_status (elderly_id, status),
    KEY idx_order_worker_status (worker_id, status),
    KEY idx_order_appointment (appointment_time),
    CONSTRAINT fk_order_elderly FOREIGN KEY (elderly_id)
        REFERENCES elderly (elderly_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_order_worker FOREIGN KEY (worker_id)
        REFERENCES care_worker (worker_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_order_item FOREIGN KEY (item_id)
        REFERENCES service_item (item_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_order_status CHECK (status BETWEEN 0 AND 5),
    CONSTRAINT ck_order_rating CHECK (rating IS NULL OR rating BETWEEN 1 AND 5)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '服务工单表';

-- ---------------------------------------------------------------------
-- 10. 预警记录表 alert_record
-- ---------------------------------------------------------------------
CREATE TABLE alert_record (
    alert_id      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '预警主键',
    elderly_id    BIGINT UNSIGNED NOT NULL                COMMENT '老人主键',
    record_id     BIGINT UNSIGNED DEFAULT NULL            COMMENT '触发的健康记录（可为空）',
    alert_type    TINYINT         NOT NULL                COMMENT '类型：1血压异常 2心率异常 3血氧偏低 4跌倒 5服务超时',
    alert_level   TINYINT         NOT NULL DEFAULT 1      COMMENT '级别：1提醒 2一般 3紧急',
    alert_time    DATETIME        NOT NULL                COMMENT '预警时间',
    content       VARCHAR(255)    NOT NULL                COMMENT '预警内容/触发值',
    status        TINYINT         NOT NULL DEFAULT 0      COMMENT '状态：0待处理 1处理中 2已关闭',
    handler_id    BIGINT UNSIGNED DEFAULT NULL            COMMENT '处理人（社区管理员）',
    handle_time   DATETIME        DEFAULT NULL            COMMENT '处理时间',
    handle_remark VARCHAR(255)    DEFAULT NULL            COMMENT '处理结果',
    create_time   DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (alert_id),
    KEY idx_alert_elderly_status (elderly_id, status),
    KEY idx_alert_time (alert_time),
    CONSTRAINT fk_alert_elderly FOREIGN KEY (elderly_id)
        REFERENCES elderly (elderly_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_alert_record FOREIGN KEY (record_id)
        REFERENCES health_record (record_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_alert_handler FOREIGN KEY (handler_id)
        REFERENCES sys_user (user_id) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT ck_alert_level CHECK (alert_level IN (1, 2, 3))
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = '预警记录表';

-- ---------------------------------------------------------------------
-- 常用查询视图：老人在册信息 + 最近一次体征
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW v_elderly_latest_health AS
SELECT e.elderly_id,
       e.elderly_name,
       c.community_name,
       h.measure_time,
       h.systolic,
       h.diastolic,
       h.heart_rate,
       h.spo2,
       h.is_abnormal
FROM elderly e
         JOIN community c ON c.community_id = e.community_id
         LEFT JOIN health_record h
                   ON h.record_id = (SELECT h2.record_id
                                     FROM health_record h2
                                     WHERE h2.elderly_id = e.elderly_id
                                     ORDER BY h2.measure_time DESC
                                     LIMIT 1)
WHERE e.status = 1;
