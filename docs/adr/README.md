# 架构决策记录

ADR 记录已经选择的路径、当时的事实和后果。这里不是待办清单；后续改变决策时新增 ADR，并在旧文件标记 superseded，不静默改写历史。

| ADR | 决策 |
|---|---|
| `0001-modular-monolith.md` | 模块化单体，而不是微服务 |
| `0002-synchronous-sqlalchemy.md` | 同步 SQLAlchemy 2 + psycopg 3 |
| `0003-uuidv4-public-ids.md` | 公开业务 ID 使用 UUIDv4 |
| `0004-api-first-single-spa.md` | OpenAPI 驱动的单一 React SPA |
| `0005-rustfs-local-object-storage.md` | 本地使用 S3 兼容的 RustFS |
| `0006-dependency-locking.md` | pyproject 声明 + requirements/pnpm 锁文件 + 清华 pip 镜像 |
