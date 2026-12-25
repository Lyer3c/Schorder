# 架构总览

## 1. 系统边界

Schorder 是校园外卖点餐平台，包含学生端、商家端和管理端。M0 只建立承载这些功能的工程底座，不实现业务页面或业务表。

```text
浏览器
  -> Vite 开发服务器（生产由 Nginx/Caddy 同源代理）
  -> FastAPI 模块化单体
       -> PostgreSQL
       -> Redis
       -> S3 兼容对象存储（开发环境为 RustFS）
```

采用模块化单体而不是微服务，原因是订单、库存、权限和支付需要清晰的事务边界；校园规模不需要先承担分布式事务、服务发现和多套部署的系统成本。

## 2. 分层与依赖方向

```text
HTTP route
  -> application service
  -> domain rule / state machine
  -> repository
  -> SQLAlchemy / PostgreSQL

adapter / connector
  -> external system (S3, email, payment, ...)
```

- `route`：HTTP 参数、鉴权 guard、DTO 和响应映射，不做业务决策。
- `service`：用例编排、事务边界、副作用顺序、审计和 outbox 的写入时机。
- `domain`：纯业务规则、状态机和守卫，不依赖 FastAPI、SQLAlchemy、Redis 或 HTTP。
- `repository`：查询、分页、锁、原子条件更新和唯一约束；不承载业务流程。
- `adapter`：外部系统协议和不确定结果转换。

平台机制位于 `apps/api/src/schorder/platform/`，业务模块位于 `apps/api/src/schorder/modules/`。M0 的 `modules/` 只有占位包，这是有意为之。

## 3. M0 平台组件

| 组件 | 位置 | 责任 |
|---|---|---|
| 配置 | `platform/config/` | 从 `SCHORDER_*` 环境变量读取并校验设置 |
| 数据库 | `platform/database/` | Engine、SessionFactory、Declarative Base 和约束命名 |
| 事务 | `platform/transaction/` | Service 使用的显式提交/回滚边界 |
| ID | `platform/ids.py` | UUIDv4 和请求 ID |
| 错误 | `platform/errors/` | 稳定错误码和统一 envelope |
| 日志与请求上下文 | `platform/observability/` | JSON 日志、request ID 中间件和上下文传播 |
| 安全基础 | `platform/security/` | CSPRNG token、token 哈希和 Argon2id 密码哈希 |
| 审计 | `platform/audit/` | 追加式 `audit_logs` 写入 |
| Outbox | `platform/outbox/` | 与业务事务同提交的 `outbox_events` 写入 |
| 健康检查 | `platform/health/` | `/health/live` 与 `/health/ready` |
| 生命周期 | `platform/lifecycle.py` | 启动资源构造和关闭释放 |

审计和 outbox 的 M0 数据表属于平台表，不是订单、商品或支付业务表。它们的真实业务使用必须等到对应模块拥有明确的动作、事件和重试策略之后。

## 4. 请求生命周期

```text
HTTP request
  -> RequestContextMiddleware
       validate or generate X-Request-ID
       bind request_id to context
  -> route
  -> service
       open transaction
       call domain and repository
       append audit / outbox when applicable
       commit
  -> response
       add X-Request-ID
       JSON log entry
```

所有错误响应保持以下形状：

```json
{
  "code": "STABLE_MACHINE_CODE",
  "message": "面向调用方的安全消息",
  "request_id": "req_...",
  "details": {}
}
```

内部异常不会把堆栈、SQL、token 或文件路径返回给浏览器；服务端只在受控日志中保留诊断信息。

## 5. 配置与运行环境

配置键统一使用 `SCHORDER_` 前缀。本地 `.env` 只保存当前机器值，`.env.example` 保存变量名和占位值。开发、测试和生产的同名键通过运行环境注入不同值，代码不按环境复制分支。

关键配置：

- `SCHORDER_DATABASE_URL`：同步 psycopg SQLAlchemy URL。
- `SCHORDER_TEST_DATABASE_URL`：真实 PostgreSQL 测试库。
- `SCHORDER_DATABASE_CONNECT_TIMEOUT_SECONDS`：数据库建立连接超时（1–60 秒，默认 3）。
- `SCHORDER_DATABASE_POOL_TIMEOUT_SECONDS`：连接池等待连接超时（1–60 秒，默认 5）。
- `SCHORDER_REDIS_URL`：Redis 连接。
- `SCHORDER_S3_*`：标准 S3 兼容对象存储配置；应用不依赖 RustFS 专有接口。

## 6. 健康检查与对象存储

- `/health/live` 只证明 API 进程能响应请求。
- `/health/ready` 当前检查 PostgreSQL 和 Redis，因为它们是 M0 请求服务的必需依赖。公开响应只返回顶层状态与每个依赖的 `ok`/`error`，不暴露异常类型、异常文本或堆栈；服务端概要日志记录依赖名、稳定错误码和异常类型，详细异常文本与 traceback 仅在受控的 DEBUG 日志中记录。
- RustFS 在 Compose 中健康检查并创建开发桶；M0 API 尚未提供文件上传，因此对象存储不参与 core readiness。引入商品媒体时需要在对应模块增加适配器和专门的服务检查。

本地服务端口默认绑定到 `127.0.0.1`。这不是生产安全边界，只是限制本地开发时被局域网意外访问。

## 7. 当前完成边界

M0 已验证：

- FastAPI 应用可启动，live/ready 可访问。
- PostgreSQL 主库与测试库可连接，Alembic 可从空库升级、降级、再升级。
- Redis 返回 `PONG`。
- RustFS 健康检查通过，`schorder-local` 桶可列举。
- 前端 Vite 应用可构建，`/health` 代理可访问 API。
- 后端 lint、格式、严格类型检查和测试通过。
- 前端 lint、类型检查、测试和生产构建通过。

M0 不包含登录、业务表、订单流程、支付、生产反向代理、生产部署或真实对象上传。
