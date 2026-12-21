# Schorder

Schorder 是面向校园场景的外卖点餐平台，目标覆盖学生端、商家端和管理端。项目采用 API-first 的模块化单体架构。

- 后端：Python 3.13、FastAPI、SQLAlchemy 2、Alembic、PostgreSQL 16。
- 前端：React 19、TypeScript、Vite、TanStack Query、Ant Design。
- 缓存与短期协调：Redis 7。
- 对象存储：标准 S3 兼容接口；本地开发使用 RustFS。
- API 契约：FastAPI OpenAPI，生成 TypeScript 类型和请求客户端。

## 当前状态

M0 工程底座已完成：

- Monorepo、根级配置和环境变量模板。
- FastAPI 生命周期、结构化 JSON 日志、请求 ID 和统一错误 envelope。
- `/health/live` 与检查 PostgreSQL/Redis 的 `/health/ready`。
- 配置、数据库、事务、UUIDv4、安全基础、审计和 outbox 机制。
- Alembic 基线迁移，可从空库升级、降级并再次升级。
- React 应用壳、路由、TanStack Query、Ant Design 和 OpenAPI 生成客户端。
- PostgreSQL、Redis、RustFS 的本地 Compose 环境。
- 后端 lint/严格类型检查/单元与集成测试，前端 lint/类型检查/测试/构建。
- GitHub Actions CI、依赖锁文件和安全审计命令。
- 架构、所有权、任务路由、威胁模型和 ADR 文档。

M0 不包含登录、用户、商品、订单、支付或其他业务功能；`apps/api/src/schorder/modules/` 当前只有占位包。

## 环境要求

- Python 3.13
- Node.js 24
- pnpm 11.25
- Docker Desktop 与 Docker Compose

## 快速开始

```powershell
python scripts/dev.py bootstrap
python scripts/dev.py up
python scripts/dev.py migrate
python scripts/dev.py migrate --test
python scripts/dev.py api
```

另开终端启动前端：

```powershell
python scripts/dev.py web
```

访问：

- 前端：`http://127.0.0.1:5173`
- API 文档：`http://127.0.0.1:8000/docs`
- Liveness：`http://127.0.0.1:8000/health/live`
- Readiness：`http://127.0.0.1:8000/health/ready`

Vite 会把 `/api`、`/health`、`/docs` 和 `/openapi.json` 代理到本地 FastAPI。

## 验证与安全

```powershell
python scripts/dev.py verify
python scripts/dev.py integration-test
python scripts/dev.py security
```

`verify` 不需要启动容器即可完成 lint、类型检查、单元测试和前端构建；`integration-test` 需要先执行 `up` 和 `migrate --test`。

## 目录

```text
Schorder/
├─ apps/
│  ├─ api/                 FastAPI、Alembic、后端测试
│  └─ web/                 React SPA、OpenAPI 生成客户端、前端测试
├─ infra/                  PostgreSQL、Redis、RustFS Compose
├─ scripts/                跨平台开发命令
├─ docs/                   架构、任务路由、威胁模型、ADR
├─ .github/workflows/      CI
├─ .env.example            环境变量模板
├─ package.json            pnpm workspace 根元数据
└─ pnpm-workspace.yaml
```

## 配置原则

- `.env` 只保存当前机器的真实值，不提交到 Git。
- `.env.example` 只保存变量名和开发占位值。
- 后端直接依赖声明在 `apps/api/pyproject.toml`；`requirements*.txt` 是生成的锁文件。
- 前端依赖由 `pnpm-lock.yaml` 锁定。
- OpenAPI JSON 与 TypeScript schema 由命令生成，不手工修改。
- 密钥、token、数据库密码、构建产物和本地卷数据不得进入 Git。

详细设计见 `docs/README.md`。
