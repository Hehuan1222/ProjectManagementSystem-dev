# ProjectManagementSystem-dev · 项目管理系统

| 项 | 内容 |
| --- | --- |
| 课程 | 软件工程 实验三 & 四（基于项目管理平台的软件系统完整开发实践） |
| 作者 | 贺欢 / 2024214353 / 重庆邮电大学 软件工程学院 |
| 技术栈 | React 18 + Vite 5 + React Router 6 ｜ Flask 3 + SQLAlchemy 2 ｜ SQLite ｜ gunicorn |
| 公网地址 | http://49.232.36.190:8001 |
| 演示账号 | 项目经理 `hehuan` / `hehuan123`；成员 `lisi` / `123456`、`wangwu` / `123456` |

![项目列表](docs/screenshots/02_项目列表.png)

## 0. 功能范围（只做这 5 项）

| 编号 | 功能 | 要点 |
| --- | --- | --- |
| F1 | 注册 / 登录 / 退出 | 注册时可选择「项目经理 / 成员」两个角色，会话用 Cookie |
| F2 | 项目管理 | 列表带完成进度；新建、编辑（项目经理或负责人）；归档（仅项目经理） |
| F3 | 任务管理 | 新建、编辑任务：标题、描述、优先级（低/中/高）、负责人、截止日期 |
| F4 | 任务状态流转 | 待办 → 进行中 → 已完成；可退回、重新打开；看板三列一键推进 |
| F5 | 统计概览 | 项目数、任务总数、三状态数量、完成率、逾期清单、按负责人统计 |

明确不做：任务评论、附件、成员邀请与项目级权限（所有登录用户都能看到全部项目）。

## 1. 本地启动

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                # 3 个账号 / 3 个项目 / 11 个任务
python run.py                 # http://127.0.0.1:5000

cd frontend && npm install && npm run build           # 构建后刷新 http://127.0.0.1:5000
# 开发模式：cd frontend && npm run dev（5173，/api 代理到 5000）
```

## 2. 接口总表（前缀 `/api`，统一 JSON）

| 分组 | 端点 | 权限 |
| --- | --- | --- |
| auth | `POST /auth/register`、`/auth/login`、`/auth/logout`，`GET /auth/me`、`/auth/users` | 公开 / 登录 |
| projects | `GET /projects`、`GET /projects/<id>`，`POST /projects`，`PUT /projects/<id>`，`POST /projects/<id>/archive` | 公开 / 登录 / 项目经理 |
| tasks | `GET|POST /projects/<id>/tasks`，`GET|PUT|DELETE /tasks/<id>`，`POST /tasks/<id>/status`、`/tasks/<id>/advance`，`GET /projects/<id>/board` | 公开 / 登录 / 项目经理（仅 DELETE） |
| stats | `GET /stats/overview` | 公开 |

错误格式 `{"error": "提示语", "details": [...]}`；401 未登录、403 角色不够、400 校验失败、404 不存在。

## 3. 领域规则

1. 状态机：`todo → doing`、`doing → todo|done`、`done → doing`，其余迁移一律 400；
2. 仅项目经理可归档项目、删除任务；任务只有「已完成」才可删除；
3. 已归档项目禁止新增任务；单项目任务上限 200（`MAX_TASKS_PER_PROJECT`）；
4. 任务排序：优先级高在前 → 截止日期早在前 → 建单顺序；
5. 截止日期早于今天且未完成 = 逾期，统计页单列；
6. 角色判定只在一处：`User.is_manager`，序列化输出 `is_manager` 给前端守卫。

## 4. 工程结构

```
ProjectManagementSystem-dev/
├── app/
│   ├── __init__.py      create_app()：蓝图、JSON 错误处理、SPA 回退
│   ├── extensions.py    db
│   ├── models.py        User / Project / Task + 角色·状态·优先级常量
│   ├── security.py      g.user 钩子；login_required / manager_required
│   ├── serializers.py   模型 → dict（含 is_manager）
│   ├── services/task_service.py   ALLOWED_TRANSITIONS 状态机、sort_tasks
│   └── api/             auth.py  projects.py  tasks.py  stats.py
├── frontend/            React 18 + Vite；src/pages 6 个页面组件
├── tests/test_api.py    11 个接口用例（unittest + 内存库）
├── docs/                uml/ wiki/ screenshots/ 报告与计划
├── config.py  run.py  seed.py  requirements*.txt  Procfile  render.yaml
```

## 5. 分支与合并

| 分支 | 做了什么 | 结局 |
| --- | --- | --- |
| `feature/frontend` | 脚手架 + 5 个页面 + 补 `is_manager`，共 3 个提交 | `--no-ff` 合并（`d7693c8`） |
| `feature/task-priority` | 任务列表 `?priority=` 筛选 + 1 个用例 | 与 `main` 改到 `list_tasks()` 同一处产生冲突，手工合并为 `ef15b92`，再合并（`c1d3746`） |

提交作者统一 `贺欢 <2024214353@stu.cqupt.edu.cn>`。

## 6. 数据与种子

- SQLite 文件 `project.db`，首次启动 `db.create_all()`；
- `python seed.py` 清空重灌：账号 hehuan/lisi/wangwu，项目「校园二手交易平台」「实验室设备预约系统」「毕业设计选题系统（已归档）」，11 个任务（含 1 条逾期）；
- `python seed.py --reset` 会先删再建。

## 7. 文档与截图索引

| 内容 | 位置 |
| --- | --- |
| UML 三图 | `docs/uml/images/01_用例图.png` / `02_类图.png` / `03_状态图.png`（脚本 `docs/uml/generate_diagrams.py`） |
| Wiki 两篇 | `docs/wiki/系统设计说明.md`、`docs/wiki/开发记录.md`（GitHub Wiki 同步） |
| 工作项与迭代 | `docs/任务拆分与迭代计划.md`（GitHub Issues #1–#6 + Milestone Sprint 1） |
| 实验报告底稿 | `docs/实验报告草稿.md` |
| 部署与排错 | `docs/部署说明.md` |
| 截图 | `docs/screenshots/01…16`（功能 6 张 + 平台 7 张 + 公网 3 张） |

## 8. 运行期常见问题

| 现象 | 原因 / 处理 |
| --- | --- |
| 首页返回 `{"error":"前端尚未构建"}`（503） | 没执行 `cd frontend && npm ci && npm run build` |
| 刷新 `/projects/1/board` 404 | 只要走 Flask 的 `serve_spa` 回退即可，别用 `python -m http.server` 直开 |
| 前端调接口全是 401 | `fetch` 要带 `credentials: "same-origin"`，或前端用 `npm run dev` 走代理 |
| `npm run build` 报 `Unexpected reserved word` | Node 版本低于 18（Ubuntu 自带 12），装 Node 20 |
| 端口被占用 | `ss -ltnp | grep 8001` 看是谁；换 `PORT` 或停掉旧进程 |
