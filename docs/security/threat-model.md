# 威胁模型

## 1. 适用范围

本文覆盖 M0 工程底座和本地开发基础设施。登录、订单、支付、商家权限、文件上传的业务安全规则尚未实现，不能把本文当作完整生产安全评估。

## 2. 资产与信任边界

资产：

- 数据库凭据、对象存储凭据和未来 session/token。
- 用户、订单、库存、支付和审计数据。
- 服务端日志、错误 envelope 和健康检查信息。
- 源代码、依赖锁文件、容器镜像和 CI 权限。

信任边界：

```text
浏览器/客户端 --HTTP--> API --SQL--> PostgreSQL
                         |-------> Redis
                         |-------> S3-compatible object storage

Git checkout --CI--> dependency install / tests / builds
Docker host  -->  local service containers
```

## 3. M0 已落地的控制

- `.env` 被忽略，仓库只保留 `.env.example` 占位值。
- PostgreSQL、Redis、RustFS 只绑定 `127.0.0.1`。
- 响应错误不返回堆栈、SQL、token 或内部路径；健康检查不返回异常类型或异常文本，诊断详情只写入服务端受控日志。
- request ID 只接受受限字符并限制长度，避免日志注入。
- 密码原语使用 Argon2id；高熵 token 使用 CSPRNG。
- SQLAlchemy 模型和 session 边界已建立，禁止在业务层使用拼接 SQL。
- 审计和 outbox 与业务事务共用 session，预留原子写入机制。
- 迁移可以从空库重放；数据库 schema 不通过 `create_all` 绕过。
- 生产依赖有 `requirements.txt` 锁文件；前端有 `pnpm-lock.yaml`；CI 运行依赖审计。
- 本地对象存储使用标准 S3 接口，应用不绑定 RustFS 专有 API。

## 4. 威胁与残余风险

| 威胁 | 当前处理 | 残余风险/后续 |
|---|---|---|
| 凭据进入 Git | `.env` 忽略、示例占位、CI 不打印 | 提交前 secret scan；生产使用 secret manager |
| 未授权访问数据库 | 只绑定 localhost | 生产网络隔离、账号最小权限、TLS、备份权限 |
| 通过错误响应窥探内部 | 统一错误 envelope、隐藏堆栈；健康检查只返回安全状态 | 日志仍可能包含路径或异常文本，需生产脱敏与访问控制 |
| 请求 ID 注入日志 | 字符/长度校验，JSON 编码 | 日志存储访问控制和保留策略 |
| Docker Hub/镜像代理被篡改 | 官方镜像、版本 tag + digest 固定，CI 校验 Compose 与 CI 镜像坐标 | 生产镜像扫描、签名、SBOM/SLSA |
| 本地开发 API 被局域网访问 | 默认仅 localhost | 禁止将开发端口暴露公网；部署时使用反向代理 |
| 未登录接口被当成安全 API | M0 不实现业务/登录，文档明确边界 | M1 认证、会话、CSRF、权限和 IDOR 测试 |
| 对象存储桶被公开 | 初始化桶为开发私有桶的默认假设 | 后续上传模块必须设置访问策略、内容校验和病毒/内容安全边界 |
| 供应链漏洞 | 锁文件、pip-audit、pnpm audit | CI 失败处理、依赖升级冷却、SBOM/镜像扫描 |

## 5. 明确未覆盖

- 真实登录、角色和资源级授权。
- 支付回调验签、防重放和对账。
- 用户上传内容的安全处理。
- 生产 TLS、CSP、HSTS、CSRF 和同源策略。
- 数据库备份、恢复演练和高可用。
- 容器逃逸、宿主机权限隔离的强安全评估。

在这些边界补齐前，开发环境不应作为公网生产环境。
