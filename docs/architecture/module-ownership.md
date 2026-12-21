# 模块所有权

本文件定义“谁能改变什么”。目录存在不等于某个层可以随意访问所有资源。

## 1. 平台与模块

### `platform` 拥有

- 跨模块的配置读取和校验。
- 数据库连接、Session 生命周期和事务基础设施。
- 请求 ID、错误 envelope、日志和健康检查。
- UUID、CSPRNG token、Argon2id 等无业务含义的安全原语。
- 审计和 outbox 的持久化机制。
- 应用启动和关闭资源。

### `platform` 不拥有

- 谁能登录、谁可以接单。
- 某个订单能否取消。
- 商品价格、库存和支付是否成功。
- 商家或管理员的业务权限判断。

### `modules` 拥有

未来业务模块拥有自己的 route、service、domain、repository、schemas 和 adapter。一个模块不得通过导入另一个模块的 SQLAlchemy 表来绕过服务边界。

## 2. 分层职责

| 层 | 可以做什么 | 禁止做什么 |
|---|---|---|
| route | HTTP 参数、认证 guard、DTO、状态码映射 | 直接写 SQL、判断业务状态转换 |
| service | 用例编排、事务、副作用顺序、审计/outbox 时机 | 把 HTTP 细节放进 domain |
| domain | 纯状态机、守卫、规则和错误分类 | 导入 FastAPI、SQLAlchemy、Redis、HTTP 客户端 |
| repository | 查询、分页、锁、条件更新、唯一约束 | 编排多个业务动作、决定授权结果 |
| adapter | 外部协议、重试/不确定结果转换 | 泄露外部 SDK 类型到 domain |

## 3. 事务与数据所有权

- 一个 service 用例拥有一个明确的事务边界。
- 业务状态变化、审计记录和 outbox 事件必须在同一事务中提交。
- repository 不能偷偷 commit；提交由 service 的事务管理器完成。
- 状态更新使用条件更新或版本字段，影响行数为 0 时由 service 解释冲突。
- 业务历史是追加写，不覆盖旧状态记录。
- 金额使用整数分；时间戳使用 UTC；公开业务 ID 使用 UUIDv4。

数据库中的 `audit_logs` 和 `outbox_events` 是平台所有权。模块只能通过 `platform/audit` 和 `platform/outbox` 的公开写入接口使用它们。

## 4. 依赖规则

```text
modules/<module>/route
  -> modules/<module>/service
  -> modules/<module>/domain
  -> modules/<module>/repository
  -> platform/database

modules/<module>/adapter
  -> external protocol

platform 不得导入 modules
platform 不得依赖某个模块的业务状态
```

跨模块协作优先通过显式 service 接口或已发布事件，不通过共享可变表或隐式全局状态。

## 5. 新增模块的最小检查

1. 明确模块拥有的数据和动作。
2. 先写 domain 规则和错误类型，再写 service 编排。
3. route 只做 HTTP 映射和 guard。
4. repository 写查询/锁/条件更新，不写业务流程。
5. 在 service 事务中写 audit/outbox（如适用）。
6. 更新 OpenAPI，生成前端类型，不手改生成文件。
7. 添加正向、负向、权限和并发/重放测试。
