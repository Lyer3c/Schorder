# 任务路由

## 1. 先判断改动类型

| 需求 | 第一落点 | 不应先改 |
|---|---|---|
| 环境变量/设置 | `apps/api/src/schorder/platform/config/` | route 或数据库表 |
| 数据库连接/会话 | `platform/database/` | 业务 service |
| 新事务或状态变化 | `modules/<module>/service.py` + `domain/` | route 直接写 SQL |
| API 入参/出参 | `modules/<module>/route.py` + schemas | domain 依赖 HTTP |
| 查询/分页/锁 | `repository.py` | route 拼 SQL |
| 错误码/envelope | `platform/errors/` | 每个 route 自己拼 JSON |
| request ID/日志 | `platform/observability/` | 业务模块 |
| 审计或 outbox | `platform/audit/` / `platform/outbox/` | 业务表里复制一套机制 |
| 健康检查 | `platform/health/` | 业务路由 |
| 前端 API 类型 | OpenAPI -> `pnpm generate:api` | 手改 `schema.d.ts` |
| 前端页面/路由 | `apps/web/src/app/` | 直接把服务端状态存进 localStorage |
| 前端数据请求 | `apps/web/src/api/` + TanStack Query | 组件里散落 fetch |

## 2. 常用命令

```powershell
python scripts/dev.py bootstrap
python scripts/dev.py up
python scripts/dev.py migrate
python scripts/dev.py migrate --test
python scripts/dev.py api
python scripts/dev.py web
python scripts/dev.py generate-api
python scripts/dev.py integration-test
python scripts/dev.py security
python scripts/dev.py verify
```

`bootstrap` 只安装依赖和生成契约；`up` 负责本地服务；`migrate --test` 只迁移测试库；`integration-test` 需要 PostgreSQL 和 Redis。

## 3. 验证矩阵

| 改动 | 最小验证 |
|---|---|
| 配置 | 单元测试 + 应用启动 |
| 数据库模型/迁移 | `upgrade head`、`downgrade base`、`upgrade head` + 集成测试 |
| route/service/domain | 单元/集成测试 + `mypy` + `ruff` |
| OpenAPI | 导出契约 + 前端 `generate:api` + 类型检查 |
| 前端页面 | Vitest + lint + typecheck + build |
| 依赖/镜像 | 锁文件复核 + 安全审计 + 可启动验证 |
| 安全边界 | 负向测试 + threat model 更新 + 审查 diff |

## 4. 新业务模块清单

```text
modules/<module>/
  __init__.py
  models.py       # 仅该模块拥有的持久化模型
  schemas.py      # API DTO
  domain.py       # 纯规则/状态机
  repository.py   # 查询和条件更新
  service.py      # 用例与事务
  route.py        # HTTP 映射
  tests/
```

M0 不创建这些空文件；在真实需求出现时按最小实现建立，避免为了目录整齐制造空抽象。
