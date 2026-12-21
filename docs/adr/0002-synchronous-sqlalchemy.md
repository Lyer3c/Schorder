# ADR 0002：同步 SQLAlchemy 2 + psycopg 3

- 状态：Accepted
- 日期：2026-12-20

## 背景

项目需要事务正确性、可测试性和清晰的 repository 边界。校园规模下数据库 I/O 未必是首要瓶颈，异步数据库访问会增加 session、线程和事务边界的认知负担。

## 决策

数据库访问采用同步 SQLAlchemy 2.0 风格和 psycopg 3：

- FastAPI 使用线程池承载同步 route/service；
- session 和事务由 service 拥有；
- 测试使用真实 PostgreSQL，不使用 SQLite 代替；
- 不在项目内同时混用异步和同步数据库 session。

## 后果

好处：

- 事务语义、回滚和测试容易推理。
- SQLAlchemy 类型和 Alembic 工作流成熟。
- repository 的条件更新和锁可以直接表达。

代价：

- 数据库高并发时依赖线程池和有界连接池。
- 不可在异步 route 内直接执行同步数据库操作。

## 触发重新评估

只有在压测证明数据库 I/O 或线程池成为主要瓶颈时，才通过 ADR 评估异步访问，而不是提前重写。
