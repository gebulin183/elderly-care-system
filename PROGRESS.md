# 项目进度（内部工作记录）

> 本文件是 agent 自用的状态记录，不是交付物。面向使用者的说明见 [README.md](README.md)。
> 更新时间：2026-11-29　当前状态：**开题报告（28 页）+ 可运行系统 + 完善后的演示数据（281 行）+ 项目总结报告（17 页）**

---

## 1. 一句话状态

《社区智慧养老服务系统》**开题报告**（28 页）、7 张图的 drawio 源文件与 PNG、10 张表的 MySQL 建表脚本与演示数据均已生成，并已在**真实 MySQL 8.4.8 实例**上跑通（含视图与 5 条约束失败演示）。2026-10-25 又按「Python 后端」要求补了一套**可运行系统**：FastAPI + React，`start.py` 一键启动，已接入本机 MySQL。全部产物同步在 `D:\projects\elderly-care-system`。

---

## 2. 需求清单与完成度

| # | 需求 | 状态 | 落点 |
|---|---|---|---|
| R1 | 选题 | ✅ 完成 | 报告 1.1~1.3 |
| R2 | 选题背景（问题） | ✅ 完成 | 报告第 2 章，表 1 |
| R3 | 解决思路（方式、技术） | ✅ 完成 | 报告第 3 章，表 2，图 1 |
| R4 | 解决了什么（功能/需求分析） | ✅ 完成 | 报告第 4 章，表 3~5，图 2 |
| R5 | 用例图 | ✅ 完成 | 图 3（16 用例 / 3 参与者 / 2 extend / 1 include） |
| R6 | ≥5 张表 | ✅ 10 张 | 表 8~17 |
| R7 | E-R 图 | ✅ 2 张 | 图 4（全局）、图 5（核心模块带属性） |
| R8 | 表设计 | ✅ 完成 | 报告 5.3 + 每表索引说明 |
| R9 | 图用 drawio.com | ✅ 7 个 .drawio | `diagrams/*.drawio` |
| R10 | 进度文档（本文件） | ✅ 完成 | `PROGRESS.md` |
| R11 | 真实数据库执行验证 | ✅ 完成 | 临时实例 8.4.8 上建库成功，见 §6 |
| R12 | 演示用查询脚本 | ✅ 完成 | `sql/demo_queries.sql`（8 组，含 EXPLAIN） |
| R13 | 约束演示脚本 | ✅ 完成 | `sql/demo_constraints.sql`（5 条预期失败） |
| R14 | 答辩讲稿与 Q&A | ✅ 完成 | `docs/演示与答辩指南.md` |
| R15 | 报告深度复核 | ✅ 完成 | `tools/check_report.py`；修掉 3 处问题，见 §6/§9 |
| R16 | PyCharm 运行环境 | ✅ 完成 | `.venv` + `requirements.txt` + `run.py`，6 步管线实测通过 |
| R17 | 可运行系统（Python 后端） | ✅ 完成 | `system/`：FastAPI + React，`start.py` 启动；见 §6 |
| R18 | 接入本机 MySQL | ✅ 完成 | 重置 root 密码 → 建库 `elderly_care` → `.env` 指向 MySQL，已跑通闭环 |
| R19 | 改名开题报告并同步内容 | ✅ 完成 | 文档改名 + 技术选型改 FastAPI + 新增第 7 章进度安排（表 18），28 页 |
| R20 | 完善演示数据 | ✅ 完成 | `tools/seed_demo.py`：281 行（4 社区/16 用户/16 老人/50 工单/118 体征/31 预警），随机种子固定，写库与导出 SQL 同源 |
| R21 | 浏览器可预览 | ✅ 完成 | `start.bat` 启动后 `http://127.0.0.1:8000` 直接可用；`docs/preview-*.png` 为六张实机截图 |
| R22 | 项目总结报告 | ✅ 完成 | `docs/项目总结报告.docx`（17 页 / 17 表 / 4 图），由 `tools/build_summary.py` 生成，复用开题报告排版 |

---

## 3. 产物与生成链

```
sql/schema.sql ──┐
                 ├─► tools/spec.py（解析 DDL：字段/类型/约束/注释/索引）
                 │        └─► tools/build_report.py ──► docs/*.docx
tools/build_diagrams.py ──► diagrams/*.drawio + diagrams/png/*.png
        └─► tools/diagrams.py（同一布局导出 PNG 与 drawio，保证一致）
```

**关键约束：报告里的表结构不是手写的，是从 `schema.sql` 解析出来的。**
改字段请改 schema.sql → 重跑 build_report.py，否则文档与脚本会漂移。

**图片同理**：改图请改 `build_diagrams.py` 的坐标/文案 → 重跑 → 再跑 build_report.py（docx 内嵌的是 PNG 字节，必须重新生成文档才更新）。

---

## 4. 关键决策记录

| 编号 | 决策 | 理由 | 若被推翻的代价 |
|---|---|---|---|
| D1 | 选题选 B（社区智慧养老），非我最初推荐的 A（二手交易） | 用户在候选中明确选择 B | 需重写全文，成本最高；图/表可复用框架 |
| D2 | 技术栈 Spring Boot + React + MySQL | 用户指定，未采用我推荐的 Vue | 仅影响表 2 与 3.2 节文案，小 |
| D3 | 全局 E-R 省略属性，另出核心模块带属性 E-R | 9 实体 × 10 属性全画会不可读；两张图分工更清楚 | 若老师坚持单张全属性图，需重画图 4 |
| D4 | 家属绑定表作为 M:N 拆解，同时保留在表设计中 | 既讲清「多对多必须拆中间表」的考点，又保证 10 张表 | 小，改图 4 的菱形说明即可 |
| D5 | 图用「同一布局数据生成 PNG + drawio」而非手工画 | 无 drawio 桌面版/无外网，且能保证文档与源文件一致 | 若需 drawio 原生的自动布局美观度，需人工微调 |
| D6 | 预警记录对健康记录的外键允许为空 | 业务上预警也可由「服务超时」等非体征事件触发 | 若收紧为非空，需改 schema + 图 4 说明 |
| D7 | 报告不写实现代码，只到「设计 + 技术选型」 | 需求只要求选题/背景/思路/需求/ER/表设计 | 若老师要系统实现章节，需新增第 6 章与代码 |

---

## 5. 环境事实（已实测，勿重复试错）

| 事实 | 结论 |
|---|---|
| Python（harness） | `C:\Users\COLORFUL\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe`（3.12，含 python-docx 1.2、Pillow、lxml、numpy/pandas）——只用于 agent 自身跑脚本 |
| Python（用户） | **Miniconda 3.13.12：`E:\minicoonda\python.exe`**；自带 lxml 6.0.2、numpy，**没有 python-docx / Pillow** |
| 项目虚拟环境 | `D:\projects\elderly-care-system\.venv`（Miniconda 3.13.12）；工具链：python-docx 1.2.0 / Pillow 13.0.0 / lxml 6.1.3；后端：fastapi 0.115.14 / uvicorn 0.35.0 / SQLAlchemy 2.0.41 / PyMySQL 1.1.1 / PyJWT 2.10.1 / bcrypt 4.3.0 |
| Node / npm | **`E:\web\node.exe` v22.14.0、`E:\web\npm.cmd` 10.9.2**；`E:\web` 默认不在 PATH，跑 npm 前要 `$env:Path = "E:\web;" + $env:Path` |
| npm 镜像 | **`https://registry.npmmirror.com` 可用**（npmjs 也可达）；`npm install --registry=...` 14 秒装完 91 个包 |
| 数据库策略 | 系统默认 SQLite（零配置）；MySQL 需凭据，用 `DATABASE_URL=mysql+pymysql://root:密码@127.0.0.1:3306/elderly_care?charset=utf8mb4` 切换 |
| PyCharm | **已装 2025.3.3：`E:\PyCharm 2025.3.3\bin\pycharm64.exe`**；打开项目根目录会自动识别 `.venv` |
| pip 镜像 | pypi.org / tsinghua 直连慢或不通；**阿里云 `https://mirrors.aliyun.com/pypi/simple/` 可用**，安装依赖时显式 `-i` |
| 控制台编码 | Windows 控制台是 GBK：Python 脚本往 stdout 打非 GBK 字符（如 ▶ ✓）会抛 UnicodeEncodeError，输出一律用 ASCII 标记 |
| matplotlib | **未安装**，出图全部用 PIL 手绘（`tools/diagrams.py`） |
| 中文字体 | `C:\Windows\Fonts\msyh.ttc`（常规）/`msyhbd.ttc`（粗体）；drawio 侧声明 Microsoft YaHei |
| drawio 桌面版 | **未安装**，只能产出 `.drawio` 文件，无法本地渲染验证 |
| LibreOffice | **未安装**，docx→PDF 需走 WPS COM |
| WPS | 已装（`KWPS.Application` 可用 COM 打开 docx 并 `SaveAs(pdf, 17)`），会驻留进程，用完需 `Quit()` |
| MySQL | 服务 `MySQL84`（8.4.8 @ 127.0.0.1:3306）**root 密码已用 `tools/reset_mysql_password.ps1` 重置**，新密码见本机 `system/backend/.env`（该文件不入库）。服务端二进制 `E:\bin\mysqld.exe`，配置 `E:\my.ini`，客户端 `E:\bin\mysql.exe`。库 `elderly_care` 已建（10 表 + 1 视图 + 13 外键） |
| 其它库 | 同实例下还有 `blog_db` / `epms` / `lsu` / `oo` / `oo2` / `test_db`，**不要动** |
| 密码重置脚本 | `tools/reset_mysql_password.ps1`（自提权，停服务→`--init-file` 执行 ALTER USER→重启服务；日志 `tools/mysql_reset.log`） |
| 临时 MySQL 实例 | 可用 `E:\bin\mysqld.exe --no-defaults --initialize-insecure --datadir=... --basedir=E:\` 起独立实例（默认端口 13306），无需凭据、不碰用户库；用完 `mysqladmin shutdown` 并删 datadir |
| 外网 | **pypi.org 不可达**，但阿里云镜像可达；`pip install` 必须带 `-i https://mirrors.aliyun.com/pypi/simple/`，否则会长时间挂起 |
| 文件写入 | 当前策略已是 `danger-full-access`，`D:\` 可直接写；**开发在 `default-workspace\elderly-care-system`，同步时用 `robocopy /MIR /XD .venv node_modules __pycache__ data`（别删 D 盘的虚拟环境和前端依赖）** |
| robocopy 退出码 | 0~7 均为成功（1=有文件复制，3=复制+删除多余文件） |

---

## 6. 校验记录（最近一次全部通过）

| 检查 | 命令 | 结果 |
|---|---|---|
| SQL 结构 | `python tools/check_sql.py` | 10 表 / 13 外键 / 10 主键 / 47 行 INSERT，列值个数一致 |
| drawio | `python tools/check_drawio.py` | 7 个文件，顶点 35/32/22/19/20/8/12，边引用全部有效 |
| docx | `python tools/check_docx.py` | 19 表（18 正文 + 1 封面）、7 图、表宽 ≤14.75cm、8 个一级标题齐全、正文汉字 8533 |
| 文档可打开 | WPS COM `ComputeStatistics` | **28 页**、19 表、7 图、字数 10740（开题报告版） |
| **真实执行** | 临时实例 8.4.8 上 `source schema.sql` + `data.sql` | 两者 exit=0；11 个对象（10 表 + 1 视图）、13 外键、6 老人 / 6 工单 / 4 预警 |
| 演示查询 | `mysql --table -e "source demo_queries.sql"` | Q1~Q8 全部有结果；EXPLAIN 命中 `idx_health_elderly_time`（Backward index scan）与 `idx_order_worker_status` |
| 约束演示 | 5 条违规语句逐条执行 | 3819(CHECK)、1062(UNIQUE)、1048(NOT NULL)、1451(RESTRICT)、1452(FK)，数据未被污染 |
| 报告深度检查 | `python tools/check_report.py` | 图 1~7、表 1~18 编号连续；8 个一级标题；正文引用全部命中（表 8~17 由区间引用覆盖）；10 表/13 外键/47 行与 SQL 一致；引号括号配对；无重复标点 |
| 页数复核 | WPS COM `ComputeStatistics` | 28 页、19 表（18 正文）、7 图、字数 10740 |
| 依赖与管线 | `.venv\Scripts\python run.py all` | 6 步全通过（建图 1.6s / 报告 1.1s / 4 项校验共 1.3s），exit=0；在临时副本中跑的干净环境验证 |
| 系统·接口 | uvicorn + Invoke-RestMethod | ping / 登录 / 统计 / 档案 / 预警 / 工单全部 200，数据与种子一致 |
| 系统·业务闭环 | 家属下单 → 护工接单/开始/完成 → 家属评价 | SO20261025225734692：待接单→已接单→服务中→已完成→已评价（5 星），状态机逐级放行 |
| 系统·预警 | 上报 178/104、血氧 92 | 自动判定异常，生成 2 条预警（血压紧急 + 血氧一般）；管理员处置后待处置数 4→3 |
| 系统·前端 | `npm run build` + FastAPI 托管 | dist 3 个文件（JS 251KB / CSS 8KB），`/` 与 `/elderly/1` 均 200，SPA 回退正常 |
| 系统·D 盘副本 | 从 D: 直接 uvicorn | 自动建库并种子（6 老人 / 6 工单 / 3 护工 / 2 待处置），`/api/ping` 返回 sqlite |
| 系统·MySQL 建库 | `mysql --default-character-set=utf8mb4 -e "source schema.sql"` | exit=0；11 个对象（10 表 + 1 视图）、13 外键；`elderly_care` 原不存在，未影响其它库 |
| 系统·MySQL 运行 | `.env` 指向 MySQL 后启动 | `/api/ping` 返回 `{"database":"mysql"}`；ORM 自动种子 6 老人 / 6 工单 / 3 护工 |
| 系统·MySQL 闭环 | 下单→接单→开始→完成→评价 + 体征预警 + 处置 | 工单 status 4 / rating 4；体征 172/106、心率 102、血氧 91 生成 3 条预警；MySQL 内数据同步为 7 工单 / 7 预警 / 9 体征 |
| 系统·前端开发模式 | `npm run dev`（D: 已装 node_modules） | 127.0.0.1:5173 与 localhost:5173 均 200；`/api` 代理回 8000 正常 |
| 系统·启动自检 | `python start.py`（NO_BROWSER=1） | 启动前打印数据库地址 `127.0.0.1:3306/elderly_care`，8099 端口 ping 返回 mysql |

> `check_docx.py` 是只读脚本，可在 D: 盘副本上直接跑（曾因写临时文件在只读路径失败，已去掉写盘）。

---

## 7. 未决事项与风险

1. **MySQL 已接入**（R18）：root 密码已重置，`.env` 已指向 `elderly_care`。注意 `.env` 与 `tools/mysql_reset.log` 含明文密码，仅限本机演示，不要外发。
   SQLite 仍是回退路径：把 `.env` 改名即可回到 `system/backend/data/elderly_care.db`；两套表结构同名同字段，但 `schema.sql` 里的视图/CHECK 只在 MySQL 侧存在。
2. **页脚域读数异常（非文档问题）**：WPS COM 读 `Footer.Range.Text` 得到的是「总页数+1」（28 页读成 29，3 页测试文档读成 4），
   换 fldSimple/复杂域、开关「首页不同」均复现，且 `Footer.Range.Information(3)` 恒返回 2，说明是 COM 读取页脚域的偏差，不是分页错误。
   若需实证，用 Word 打开按 Ctrl+A → F9 看页脚即可。
3. **目录是自动域**，用户首次打开需 `Ctrl+A → F9`；WPS 可能不认 `w:updateFields`，属已知行为。
4. **封面信息为空白下划线**，需用户填写姓名/学号/班级/教师。
5. **人口数据为公开口径的约数**（≈3 亿、20%+、失能半失能约 4000 万），未标注具体年份来源，若老师要求严格引用需替换为指定统计年鉴。
6. 图 5 中「包含」关系箭头进入 `service_item` 的左上角略显拥挤，属观感问题，未处理。
7. **设计与实现的偏差已消除**：报告表 2 已改为 FastAPI + SQLAlchemy + PyMySQL + React/Vite + MySQL 8.4（R19），全文无 Spring 残留。
8. **前端依赖已装到 D:**：`system/frontend/node_modules` 已 `npm install`（91 包）。同步时务必 `/XD node_modules`，否则会被删掉；换机器需重装。
9. **我的后台任务会随会话结束被终止**：用 `job` 起的 uvicorn 已经死过两次（无输出、exit 1）。
   长期运行必须用项目自带的 `start.bat`（独立 cmd 窗口，不挂在我的进程树下），停止用 `stop.bat`。

---

## 8. 下一步候选（按用户可能的追加）

- [ ] 用户给 MySQL 凭据 → 在系统里切 `DATABASE_URL` 走 MySQL（需先执行 `sql/schema.sql`）
- [x] 已接本机 MySQL（R18），`.env` 指向 `elderly_care`
- [ ] 若老师要求报告里体现「已实现」，在报告补一节说明 Spring Boot → FastAPI 的偏差（或改表 2）
- [ ] 老师要求「系统实现」章节 → 加第 6 章：接口清单、关键代码片段、页面截图（需新增图 8~10）
- [ ] 需要答辩 PPT → 用同一份图与表生成 10~12 页（python-pptx，图可直接复用 PNG）
- [ ] 换学校模板（页边距/字体/封面） → 改 `build_report.py` 的 `setup_styles`/`cover`
- [ ] 要单张全属性 E-R 图 → 重画图 4，9 实体 × 属性椭圆，需扩画布到 ~2200×1600
- [ ] 加触发器/存储过程（如工单完成后回写护工均分） → schema.sql 追加，并在 5.4 节补充说明

---

## 9. 变更日志

| 日期 | 变更 |
|---|---|
| 2026-10-24 | 建目录；定题 B；画 7 张图（3 轮修版：连线穿框、标签压线、虚线双边框）；写 10 表 DDL + 47 行数据并通过校验；生成 27 页报告；WPS 导出 PDF 验证；同步到 D: |
| 2026-10-24 | 新增本文件 `PROGRESS.md`，把环境事实与决策从对话上下文固化下来 |
| 2026-10-25 | 用 `E:\bin\mysqld.exe` 起临时实例（13306）真实执行 DDL/DML；新增 `sql/demo_queries.sql`（8 组）、`sql/demo_constraints.sql`（5 条违规）、`docs/演示与答辩指南.md`；修掉 Q2 的「无数据」判定、Q6 平均分空值、Q7 三表 JOIN 金额翻倍；实例用完即停并删除 datadir |
| 2026-10-25 | 报告深度复核：新增 `tools/check_report.py`；修正表 6（删掉悬空的「用例编号 UC-FAM-03」、参与者改为家属）、§5.1 补充「处理」联系说明、README 用例数 15→16；复核 27 页/18 表/7 图。另记两条教训：① PowerShell 的 `Get-Content -replace` 会破坏 UTF-8 中文（已从 D: 备份恢复，之后一律用 edit 工具或 Python 改文本）② WPS COM 读页脚域得「总页数+1」，属读数偏差 |
| 2026-10-25 | 配置 PyCharm 运行环境：用 Miniconda 3.13.12 在项目根建 `.venv`，经阿里云镜像装 python-docx/Pillow/lxml；新增 `requirements.txt`、`run.py`（build/check/all 三模式）；在临时副本实测 6 步全通过。修复 `run.py` 首版用 ▶/✓ 导致 GBK 控制台 UnicodeEncodeError |
| 2026-10-25 | 新增可运行系统 `system/`：FastAPI（10 张 ORM 表、JWT+bcrypt、三类角色与数据权限、工单状态机、阈值预警、统计）+ React 18（登录/看板/档案详情/工单/预警/管理）；默认 SQLite 零配置，`DATABASE_URL` 可切 MySQL。修复 seed 中「预警先于健康记录插入」的 FK 报错（改为 flush 后引用真实 record_id）。端到端实测：下单→接单→开始→完成→评价、体征触发 2 条预警、预警处置、D 盘副本自启动 |
| 2026-10-25 | 改名开题报告并同步内容：文件名/封面/文档属性改为「开题报告」；摘要补原型实现；表 2 技术选型改为 FastAPI + SQLAlchemy + PyMySQL + React/Vite + MySQL 8.4（Redis/MinIO/定时任务标注为扩展未启用）；3.2/3.3/6.2 措辞对齐实现；新增第 7 章「进度安排与预期成果」（表 18），原总结顺延为第 8 章；参考文献 [4] 换成 FastAPI 文档。报告 28 页 / 19 表（18 正文）/ 7 图 |
| 2026-10-25 | 接入本机 MySQL：试 `admin123` 等 5 个密码均 1045；改用 `tools/reset_mysql_password.ps1`（自提权 + `--init-file`，用户执行）把 root 密码重置成功；建库 `elderly_care`（10 表 + 视图 + 13 外键）、写 `.env`、重启系统，`/api/ping` 变为 mysql，并重跑一遍工单/预警闭环 |
| 2026-10-26 | 排查「前端无法运行」：①D 盘 `system/frontend` 缺 `node_modules`（同步时被排除）→ 已 `npm install`；②后端未运行 → 已启动；③Vite 只绑 IPv6 的 localhost，`127.0.0.1:5173` 连不上 → `vite.config.js` 加 `host: true` + `strictPort`；④MySQL 认证缓存过期后报 `cryptography is required` → 安装 `cryptography` 并写入 backend requirements。另给 `start.py` 加数据库预检与友好报错，README 补「跑不起来排查表」 |
| 2026-10-26 | 后台 uvicorn 两次随会话终止（exit 1、无输出）。改为独立窗口：新增 `start.bat`（检查 .venv / dist、启动并保留窗口）与 `stop.bat`（按端口结束进程），用 `Start-Process cmd /c start.bat` 拉起并验证 8000 可访问 |
| 2026-11-22 | 初始化本地 git 仓库（`main` 分支，首个提交 69 文件 / 1.58 MB）：新增 `.gitignore`（排除 `.venv`、`node_modules`、`system/backend/data`、`dist`、`.env`）；提交前脱敏——README 里的真实 MySQL 密码改为占位符、PROGRESS 两处提及去掉明文、`tools/reset_mysql_password.ps1` 去掉默认密码并要求显式传参。git 身份设为 `gebulin183` + GitHub noreply 邮箱。**尚未配置远程仓库** |
| 2026-11-29 | 推到 GitHub `gebulin183/elderly-care-system`（SSH + main，首个提交 78e0446 / 69 文件） |
| 2026-11-29 | 完善演示数据：写 `tools/seed_demo.py`（固定种子、主键显式、日期相对今天、写库同时导出 `sql/data.sql`），规模从 47 行扩到 281 行；修五处问题——①家属重复绑定违反 `uk_bind_elderly_user`（补 wangfang/uid 16）②PowerShell 改写脚本导致中文乱码（改为整体重写文件）③旧 data.sql 的 bcrypt 摘要与 123456 不匹配（重新生成并固定）④工单只覆盖 1/4 老人（改正取模方式）⑤异常日期未被抽样导致预警缺失（改为并入 spike 日期）；另把「今天」的体征与随访预警时间夹到当前时刻之前，消除未来时间戳 |
| 2026-11-29 | 新增 `tools/build_summary.py` 与 `docs/项目总结报告.docx`（17 页 / 17 表 / 4 图，含实机截图）；过程中修排版问题：①重复分页导致空白页（改用 `pageBreakBefore`）②代码块被两端对齐拉散（改左对齐）③表格跨页留下孤立行（加 `cantSplit` + `keep_with_next`）④插图后溢出产生空白页；表号统一重排为 1~17 |
| 2026-11-29 | 数据量口径修正：全表合计 281 行（此前多处写作 271），同步改 `build_report.py`、`build_summary.py`、`check_report.py`、`README.md`；`check_report` / `check_docx` 均通过 |
| 2026-12-11 | 把两张 E-R 图（PNG + drawio）复制到 `docs/`；`build_summary.py` 新增 2.3 数据库设计板块：2.3.1 全局 E-R（图 1）、2.3.2 核心模块 E-R（图 2）、2.3.3 十条表清单（表 6）、2.3.4 完整性约束与索引（5 条），并裁掉图片留白；截图题注顺延为图 3~6、表 1 证据加「开题报告」前缀、删掉 2.4 与 2.3.4 重复的索引条目、修正表 11/12 超宽（17.8→14.6 cm）。报告 19 页 / 18 表 / 6 图 |
| 2026-12-11 | 桌面交付包更新：`报告/项目总结报告.docx` 覆盖为新版（hash 一致），清掉 `源码/system/backend/app/__pycache__` 与空 `data/`，用 Python zipfile 重打 `社区智慧养老系统-交付包.zip`（86 条目 / 3.07 MB，无 .env、无 .venv、无 pyc） |
