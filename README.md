# 项目管理系统（ProjectManagementSystem-dev）

> 课程实验：基于项目管理平台的软件系统完整开发实践
> 作者：贺欢　学号：2024214353　重庆邮电大学 软件工程
> 技术架构：**前后端分离**，前端 React 18（Vite 构建）+ 后端 Flask REST API + SQLite 持久化

![项目列表](docs/screenshots/02_项目列表.png)

## 一、系统简介

一个轻量的团队项目管理工具，覆盖「项目 → 任务 → 状态流转 → 统计」的完整闭环，共 5 个核心功能：

| # | 核心功能 | 说明 |
| --- | --- | --- |
| 1 | 用户注册 / 登录 / 退出 | 角色分为项目经理与普通成员，会话用 Cookie 维持 |
| 2 | 项目管理 | 项目列表、新建、编辑、归档（仅项目经理可归档） |
| 3 | 任务管理 | 项目下新建/编辑任务，设置优先级、负责人、截止日期 |
| 4 | 任务状态流转 | 待办 → 进行中 → 已完成（看板三列 + 一键推进） |
| 5 | 统计概览 | 项目数、任务总数、各状态数量、完成率、逾期任务、按人统计 |

## 二、技术栈

| 层次 | 选型 | 说明 |
| --- | --- | --- |
| 前端 | React 18 + React Router 6 + Vite 5 | 单页应用，手写 CSS 响应式，无 UI 库依赖 |
| 后端 | Python 3.12 + Flask 3 + Flask-SQLAlchemy 3 | 蓝图分模块，接口统一返回 JSON |
| 数据库 | SQLite | 零配置单文件；设置环境变量 `DATABASE_URL` 可切 MySQL/PostgreSQL |
| 部署 | gunicorn + 单进程托管前端产物 | 构建后将 `frontend/dist` 交给 Flask，同源无跨域 |

## 三、目录结构

```
ProjectManagementSystem-dev/
├── app/
│   ├── __init__.py        应用工厂：注册蓝图、JSON 错误处理、托管前端 dist
│   ├── extensions.py      db = SQLAlchemy()
│   ├── models.py          User / Project / Task 与状态、优先级常量
│   ├── security.py        登录态（g.user）、login_required、manager_required
│   ├── serializers.py     模型 → JSON
│   ├── services/
│   │   └── task_service.py  任务状态机（合法迁移 + 看板排序）
│   └── api/
│       ├── auth.py        注册 / 登录 / 退出 / 当前用户 / 成员列表
│       ├── projects.py    项目列表 / 详情 / 新建 / 编辑 / 归档
│       ├── tasks.py       任务列表 / 新建 / 编辑 / 删除 / 状态流转 / 看板
│       └── stats.py       统计概览
├── frontend/              React 18 + Vite 前端工程（构建产物在 dist/）
├── tests/test_api.py      10 个接口测试（unittest）
├── docs/
│   ├── uml/               UML 图（生成脚本 + SVG + PNG）
│   ├── wiki/              《系统设计说明》《开发记录》
│   ├── screenshots/       功能演示截图
│   ├── 任务拆分与迭代计划.md
│   ├── 实验报告草稿.md
│   └── 部署说明.md
├── config.py              配置（SECRET_KEY、DATABASE_URL、业务上限）
├── run.py                 开发启动入口
├── seed.py                演示数据初始化
├── requirements.txt / requirements-prod.txt
├── Procfile / render.yaml 部署描述
└── README.md
```

## 四、快速开始（本地）

```bash
# 1) 后端
python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                      # 写入演示数据
python run.py                       # http://127.0.0.1:5000

# 2) 前端（生产预览，另开终端在项目根目录执行）
cd frontend && npm install && npm run build
# 之后刷新 http://127.0.0.1:5000 即为完整页面
```

开发模式（热更新）：后端 `python run.py`，前端 `cd frontend && npm run dev`（5173 端口，`/api` 代理到 5000）。

## 五、演示账号

| 角色 | 用户名 | 密码 | 说明 |
| --- | --- | --- | --- |
| 项目经理 | `hehuan` | `hehuan123` | 可归档项目、删除已完成任务 |
| 成员 | `lisi` | `123456` | 可新建/编辑/流转任务 |
| 成员 | `wangwu` | `123456` | 同上 |

## 六、核心业务规则

1. 任务状态只能按 **待办 → 进行中 → 已完成** 推进；可退回（进行中→待办）或重新打开（已完成→进行中），不能从待办直接跳到已完成。
2. 只有**项目经理**能归档项目、删除任务；任务只有**已完成**才允许删除。
3. 已归档项目不能再新增任务。
4. 任务按「优先级高在前 → 截止日期早在前 → 创建顺序」排序。
5. 截止日期早于今天且未完成的任务计为**逾期**，在统计页单列。

## 七、接口一览

| 方法 | 路径 | 权限 | 说明 |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | 公开 | 注册（可指定角色） |
| POST | `/api/auth/login` | 公开 | 登录 |
| POST | `/api/auth/logout` | 公开 | 退出 |
| GET | `/api/auth/me` | 公开 | 当前登录用户（未登录返回 null） |
| GET | `/api/auth/users` | 登录 | 用户列表（任务指派下拉） |
| GET | `/api/projects` | 公开 | 项目列表（含任务进度） |
| POST | `/api/projects` | 登录 | 新建项目 |
| GET | `/api/projects/<id>` | 公开 | 项目详情 |
| PUT | `/api/projects/<id>` | 登录 | 编辑项目 |
| POST | `/api/projects/<id>/archive` | 项目经理 | 归档项目 |
| GET | `/api/projects/<id>/tasks` | 公开 | 任务列表（status / assignee_id 筛选） |
| POST | `/api/projects/<id>/tasks` | 登录 | 新建任务 |
| GET | `/api/tasks/<id>` | 公开 | 任务详情 |
| PUT | `/api/tasks/<id>` | 登录 | 编辑任务 |
| DELETE | `/api/tasks/<id>` | 项目经理 | 删除（仅已完成） |
| POST | `/api/tasks/<id>/status` | 登录 | 指定目标状态流转 |
| POST | `/api/tasks/<id>/advance` | 登录 | 看板一键推进 |
| GET | `/api/projects/<id>/board` | 公开 | 看板三列数据 |
| GET | `/api/stats/overview` | 公开 | 统计概览 |

## 八、测试

```bash
python -m unittest discover -s tests -v     # 10 个接口用例
```

覆盖：公开接口免登录、注册/登录/退出、重复用户名、未登录 401、必填校验、
状态流转闭环、非法迁移拒绝、权限 403（成员删任务）、仅已完成可删除、
归档项目禁止新增任务、看板列与统计数字。

## 九、UML 设计图

| 图 | 文件 | 要点 |
| --- | --- | --- |
| 用例图 | `docs/uml/images/01_用例图.png` | 3 参与者、12 用例、4 处 «include»、1 处 «extend» |
| 类图 | `docs/uml/images/02_类图.png` | 6 个类：User / Project / Task + TaskService + 两个枚举 |
| 状态图 | `docs/uml/images/03_状态图.png` | 任务 4 状态（待办/进行中/已完成/已删除）+ 迁移事件 |

| 页面 | 截图 |
| --- | --- |
| 项目列表 | `docs/screenshots/02_项目列表.png` |
| 看板视图 | `docs/screenshots/05_看板视图.png` |

## 十、Git 分支与协作流程

- 主分支 `main` 保持可运行，功能在独立分支开发后 `--no-ff` 合并：
  - `feature/frontend`：React 前端脚手架与页面；
  - `feature/task-priority`：任务优先级筛选（与 main 在同一文件同一位置产生冲突，已手工解决）。
- 提交信息用 `feat / fix / docs / style / test / chore / merge` 前缀。

## 十一、文档索引

| 文档 | 位置 |
| --- | --- |
| 系统设计说明（Wiki） | `docs/wiki/系统设计说明.md` |
| 开发记录（Wiki） | `docs/wiki/开发记录.md` |
| 工作项与迭代计划 | `docs/任务拆分与迭代计划.md` |
| 实验报告草稿 | `docs/实验报告草稿.md` |
| 部署说明 | `docs/部署说明.md` |
