# 社区智慧养老服务系统 · 开题报告与原型

本目录是本次课程设计的全部材料，包含 **Word 报告**、**7 张图的 drawio 源文件与 PNG**、
**MySQL 建表脚本与演示数据**，以及用于复现和校验的 Python 脚本。

> 说明：交付物包含四层——**设计文档 + 数据库脚本**、**生成/校验工具链**、
> **`system/` 下的可运行系统**，以及**项目总结报告与实机截图**。
> 系统用 FastAPI + React 实现报告中的三类角色与五条业务主线，`start.bat` 一键启动；
> `run.py` 只负责重新生成图表与报告，不启动业务系统。

---

## 一、需求对照

| 题目要求 | 完成情况 | 位置 |
|---|---|---|
| 选题 | 已定题并说明研究范围与边界 | 报告第 1 章 |
| 选题的背景（问题） | 现状痛点表 + 三条核心问题归纳 + 同类系统不足 | 报告第 2 章、表 1 |
| 解决的思路（方式、技术） | 总体思路、技术选型（Spring Boot 3 + React 18 + MySQL 8）、架构图、4 个关键技术点 | 报告第 3 章、表 2、图 1 |
| 解决了什么（功能/需求分析） | 角色分析、7 个功能模块、非功能需求 | 报告第 4 章、表 3~5、图 2 |
| 用例图 | 3 个参与者、16 个用例、include / extend 关系 | 图 3（报告 4.4 节） |
| 至少 5 张表 | **10 张表**（超出要求），含 13 个外键、唯一约束与 CHECK 约束 | 报告表 8~17、`sql/schema.sql` |
| E-R 图 | 全局 E-R 图（9 实体 9 联系）+ 核心模块带属性 E-R 图 | 图 4、图 5 |
| 表设计 | 字段级设计：字段名 / 类型 / 约束 / 说明 + 索引说明 | 报告 5.3 节 |
| 图用 drawio.com 画 | 7 个 `.drawio` 源文件，可直接在 app.diagrams.net 打开编辑 | `diagrams/*.drawio` |

---

## 二、目录结构

```
elderly-care-system/
├─ docs/
│   ├─ 社区智慧养老服务系统-开题报告.docx   ← 开题报告（28 页，18 张表 + 7 张图）
│   ├─ 项目总结报告.docx                   ← 项目总结（实现、数据、测试与复盘）
│   ├─ 演示与答辩指南.md                   ← 演示脚本、预设问答、翻车预案
│   └─ preview-*.png                       ← 系统实机截图（看板 / 工单 / 档案 / 预警 / 登录）
├─ diagrams/
│   ├─ 01-系统总体架构图.drawio
│   ├─ 02-系统功能模块图.drawio
│   ├─ 03-系统用例图.drawio
│   ├─ 04-全局E-R图.drawio
│   ├─ 05-核心模块E-R图.drawio
│   ├─ 06-服务工单状态迁移图.drawio
│   ├─ 07-预警处置流程图.drawio
│   └─ png/                      ← 与上面一一对应的 PNG（报告内嵌用）
├─ sql/
│   ├─ schema.sql                ← 建库建表 + 索引 + 外键 + CHECK + 视图
│   └─ data.sql                  ← 演示数据（281 行，由 tools/seed_demo.py 生成）
├─ tools/
│   ├─ diagrams.py               ← 绘图引擎（同一份布局导出 PNG 与 drawio）
│   ├─ build_diagrams.py         ← 7 张图的布局定义
│   ├─ spec.py                   ← 从 schema.sql 解析表结构
│   ├─ build_report.py           ← 生成开题报告
│   ├─ build_summary.py          ← 生成项目总结报告
│   ├─ seed_demo.py              ← 生成演示数据（写 MySQL + 导出 data.sql）
│   ├─ check_sql.py              ← SQL 结构校验
│   ├─ check_drawio.py           ← drawio 文件校验
│   ├─ check_docx.py             ← 文档结构与图表数量校验
│   └─ check_report.py           ← 报告深度检查（图表编号、数字一致性、文字问题）
├─ system/                       ← 可运行系统（FastAPI + React）
│   ├─ backend/app/              ← 模型、路由、鉴权、种子数据
│   └─ frontend/                 ← React 源码；dist/ 为构建产物（后端直接托管）
├─ start.bat / stop.bat          ← 一键启动 / 停止（独立窗口，关掉即停止）
├─ start.py                      ← 启动入口（数据库自检 + 建表 + 托管前端）
├─ .venv/                        ← 虚拟环境（Python 3.13，已装依赖）
├─ run.py                        ← 重新生成图表/报告并校验（工具链入口）
├─ requirements.txt              ← 工具链依赖清单
├─ PROGRESS.md                   ← 开发过程记录（决策、踩坑、校验）
└─ README.md
```

---

## 三、怎么用

### 0. 在 PyCharm 中打开并运行（虚拟环境已配好）

项目根目录自带 `.venv`（Python 3.13.12），已装两类依赖：
工具链（`python-docx` / `Pillow` / `lxml`）与后端（`fastapi` / `uvicorn` / `SQLAlchemy` / `PyMySQL` / `PyJWT` / `bcrypt`）。

1. PyCharm → **Open** → 选择 `D:\projects\elderly-care-system`；
2. 右下角提示解释器时选 `.venv`；若没提示：
   **Settings → Project → Python Interpreter → Add Interpreter → Add Local → Existing**
   → 选 `.venv\Scripts\python.exe`；
3. 右键 `run.py` → **Run 'run'**（重新生成图表与报告），
   或右键 `start.py` → **Run 'start'**（启动业务系统，见第五节）；

```bash
.venv\Scripts\python run.py          # 重新生成图表与报告，并跑全部校验
.venv\Scripts\python run.py check    # 只校验，不改文件
```

换到别的机器（没有 `.venv`）时重建：

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
.venv\Scripts\pip install -r system\backend\requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
cd system\frontend && npm install --registry=https://registry.npmmirror.com && npm run build
```

> 本机 pypi.org 不可达，用阿里云镜像；若你的网络正常，去掉 `-i` 参数即可。

### 1. 打开 / 修改报告

用 Word 或 WPS 打开 `docs/社区智慧养老服务系统-开题报告.docx`。

> 目录是自动域：首次打开若显示提示文字，按 **Ctrl+A → F9**（或右键“更新域”）即可生成目录与页码。

**封面信息需要你补**：专业班级、姓名、学号、指导教师（表格中的空白下划线处直接填写）。

### 2. 修改或重画图

1. 浏览器打开 <https://app.diagrams.net>（drawio.com 的正式地址）；
2. “文件 → 打开”选择 `diagrams/` 下的 `.drawio` 文件；
3. 修改后“文件 → 导出为 → PNG”，覆盖 `diagrams/png/` 中的同名文件；
4. 运行 `python tools/build_report.py` 重新生成报告，图即更新。

图中的所有坐标都写在 `tools/build_diagrams.py` 里，与 drawio 源文件同源生成，改完 PNG 无需再改文档。

### 3. 建库

```bash
mysql -u root -p < sql/schema.sql
mysql -u root -p elderly_care < sql/data.sql
```

`schema.sql` 会先 `DROP DATABASE IF EXISTS elderly_care` 再重建，**请确认没有同名数据库**。

演示数据规模（`sql/data.sql`，281 行）：

| 表 | 行数 | 说明 |
|---|---|---|
| community | 4 | 四个社区网格 |
| sys_user | 16 | 2 管理员 + 8 家属 + 6 护工，密码统一 `123456` |
| elderly | 16 | 15 位在册 + 1 位已故（用于验证状态过滤） |
| family_bind | 20 | 一位主要联系人 + 少量次要绑定 |
| care_worker | 6 | 覆盖初/中/高三级，均分由评价回写 |
| service_item | 8 | 助浴、陪诊、保洁、康复、代购、夜护、检测、慰藉 |
| health_record | 118 | 近 14 天体征，24 条异常，按阈值派生预警 |
| exam_record | 12 | 近半年体检，含 BMI 与总检结论 |
| service_order | 50 | 状态 0~5 全覆盖（8/7/5/9/14/7） |
| alert_record | 31 | 三级别 + 处理中/已关闭 + 跌倒、超时等非体征预警 |

数据不是手写的，而是由 `tools/seed_demo.py` 按固定随机种子生成：
写库的同时把同一份数据导出为 `sql/data.sql`，两边永远一致。

```bash
.venv\Scripts\python tools\seed_demo.py            # 重新生成并写入 MySQL
.venv\Scripts\python tools\seed_demo.py --dry-run  # 只导出 SQL，不动数据库
```

### 4. 重新生成与自检

```bash
python tools/build_diagrams.py   # 重画 7 张图（PNG + drawio）
python tools/build_report.py     # 重新生成 Word
python tools/check_sql.py        # 校验表结构、外键、INSERT 列数
python tools/check_drawio.py     # 校验 drawio XML 结构与引用
python tools/check_docx.py       # 校验表格数、图片数、表宽、章节完整性
python tools/check_report.py     # 校验图表编号、正文引用、数字一致性、文字问题
```

---

## 四、设计要点速览

- **数据模型**：以 `elderly` 为中心，`community` 组织归属，`family_bind` 拆解家属与老人的 M:N，
  `health_record` / `exam_record` 记录体征与体检，`service_order` 串起老人、护工与服务项目，
  `alert_record` 回指触发它的体征记录——形成可追溯的闭环。
- **约束设计**：健康/体检/绑定类数据随档案级联删除；社区被引用时禁止删除；
  工单的护工字段在护工删除时置空以保留历史；枚举字段用 CHECK 限定。
- **索引设计**：`(elderly_id, measure_time)` 支撑体征曲线，`(worker_id, status)` 支撑护工待办，
  `(elderly_id, user_id)` 唯一索引既防重复绑定又支撑查询。

---

## 五、可运行系统（FastAPI + React）

报告里的表结构已经落成一套能启动、能点开的系统，放在 `system/` 下。

### 启动

**最简单：双击 `start.bat`**（窗口不要关，关掉即停止服务）。

或命令行：

```bash
.venv\Scripts\python start.py
```

浏览器打开 <http://127.0.0.1:8000>；接口文档在 `/docs`。
在 PyCharm 里右键 `start.py` → Run 也可以；停止服务用 `stop.bat`（或直接关窗口）。

### 演示账号（密码均为 `123456`）

| 账号 | 角色 | 能做什么 |
|---|---|---|
| `admin` | 社区管理员（阳光社区） | 全部数据；建档、派单、处置预警、统计 |
| `zhangwei` | 社区管理员（幸福里社区） | 同上，但只看本社区数据 |
| `zhaoming` | 家属 | 只看绑定的老人（王秀兰、马秀英）；预约、评价、取消 |
| `wangli` | 护工 | 只看本社区工单；接单、开始/完成、上报体征 |

登录页右下角有「快速切换演示身份」按钮，点一下即填好账号密码。
其余家属账号：`liufang`、`sunqiang`、`chenjing`、`yangguang`、`xufeng`、`hanmei`、`wangfang`；
其余护工账号：`zhangyong`、`zhoumin`、`liuyang`、`zhaolei`、`sunli`。

### 界面预览

| | |
|---|---|
| ![登录](docs/preview-login.png) | ![看板](docs/preview-dashboard.png) |
| 登录页（含演示身份快切） | 总览看板：社区聚合、工单分布、7 天异常趋势、待处置预警 |
| ![工单](docs/preview-orders.png) | ![档案](docs/preview-elderly.png) |
| 服务工单：状态筛选、接单/开始/完成/取消 | 老人档案：体征趋势、最近体征、体检记录、服务记录 |
| ![预警](docs/preview-alerts.png) | ![系统管理](docs/preview-admin.png) |
| 健康预警：分级、处置、关闭 | 系统管理：用户、社区网格、服务项目维护 |

> 截图由 `msedge --headless` 实机拍摄，数据来自本文档的演示数据。

### 已实现的功能

- **档案**：老人列表/详情、家属绑定、体检记录；管理员可新建档案
- **健康**：体征录入 → 按阈值自动判定（收缩压 ≥140、血氧 <95、心率 55~100 之外）→ 生成分级预警
- **预警**：待处理/处理中/已关闭；管理员填写处置结果后关闭
- **工单**：预约 → 待接单 → 已接单 → 服务中 → 已完成 → 已评价；支持取消；管理员可指定护工派单
- **统计**：在看板按社区聚合老人数、工单数、金额、预警数，并给出 7 天异常趋势
- **权限**：JWT 鉴权 + 角色（1 家属 / 2 护工 / 3 管理员）+ 数据范围隔离

### 数据库

系统当前连的是**本机 MySQL 84**（8.4.8 @ `127.0.0.1:3306`，库 `elderly_care`），
配置在 `system/backend/.env`：

```
DATABASE_URL=mysql+pymysql://root:<你的密码>@127.0.0.1:3306/elderly_care?charset=utf8mb4
```

> `.env` 已被 `.gitignore` 排除，仓库里只保留 `.env.example`，密码不要提交。

启动后 `/api/ping` 返回 `{"database": "mysql"}` 即为 MySQL；表结构与 `sql/schema.sql` 完全一致
（10 张表 + 1 个视图 + 13 个外键）。

**想零依赖快速跑？** 把 `.env` 改名为 `.env.bak`，系统会自动回退到 SQLite
（`system/backend/data/elderly_care.db`，首次启动自动建表并写演示数据）。

**忘了 MySQL 密码？** 用 `tools/reset_mysql_password.ps1`（右键“使用 PowerShell 运行”，
会自动申请 UAC），传什么密码就重置成什么（默认值请自行修改），日志在同目录 `mysql_reset.log`。
该脚本只动 `MySQL84` 服务，不会删除任何数据库。

> 注意：`.env` 与 `mysql_reset.log` 里有明文密码，只用于本机演示，别提交到公开仓库。

### 前端二次开发

```bash
cd system/frontend
npm install --registry=https://registry.npmmirror.com
npm run dev        # http://127.0.0.1:5173，自动代理 /api 到 8000
npm run build      # 产物进 dist/，后端会直接托管
```

> 开发模式要同时开着后端（8000），否则页面能打开但接口全部 502。
> `vite.config.js` 里已把 `host` 设为 `true`，所以 `127.0.0.1:5173` 和 `localhost:5173` 都能访问。

### 跑不起来时先看这张表

| 现象 | 原因 | 处理 |
|---|---|---|
| `'vite' 不是内部或外部命令` / `Cannot find module 'vite'` | 没装前端依赖（`node_modules` 不在仓库里） | `cd system/frontend` 后 `npm install --registry=https://registry.npmmirror.com` |
| 打开 `http://127.0.0.1:8000` 连不上 | 后端没启动，或之前的窗口被关掉了 | 双击 `start.bat`；确认窗口里显示 `Uvicorn running on http://127.0.0.1:8000` |
| 打开 `127.0.0.1:5173` 连不上，但终端提示 `Local: http://localhost:5173` | Vite 只监听了 IPv6 的 localhost | 已改 `host: true`；若还不行，删掉 `system/frontend/node_modules/.vite` 再 `npm run dev` |
| 启动报 `'cryptography' package is required` | MySQL 8 的 `caching_sha2_password` 认证缺依赖 | `.venv\Scripts\pip install cryptography -i https://mirrors.aliyun.com/pypi/simple/` |
| 启动报 `1045 Access denied` | `.env` 里的密码不对 | 改 `.env`，或跑 `tools/reset_mysql_password.ps1` |
| 页面白屏、控制台 `/assets/index-xxx.js` 404 | `dist` 不存在或版本对不上 | `cd system/frontend && npm run build`，再重启后端 |
| `Port 5173 is already in use` | 端口被占用（可能已有 dev server 在跑） | 关掉旧窗口，或临时 `npm run dev -- --port 5174` |

---

## 六、已知说明

- 数据库已接入本机 MySQL 84（`elderly_care` 库，表结构与 `sql/schema.sql` 一致）；
  root 密码已通过 `tools/reset_mysql_password.ps1` 重置，配置见 `system/backend/.env`。
  换机器时记得重新执行 `sql/schema.sql` 并改 `.env`。
- 报告中的人口数据引自国家统计局公开口径（约 3 亿、占比 20%+、失能半失能约 4000 万），
  如你的课程要求具体年份口径，可自行替换。
- 预警阈值（收缩压 140、血氧 95% 等）为演示值，实际应按社区医生建议配置。
