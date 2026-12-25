# Schorder API

FastAPI 模块化单体后端，使用同步 SQLAlchemy 2 + psycopg 3。

## 结构

```text
src/schorder/
├─ main.py                 应用工厂和 ASGI 入口
├─ api/                    顶层 HTTP router
├─ platform/               配置、数据库、事务、错误、日志、安全、审计、outbox、健康
└─ modules/                业务模块（M0 仅占位）
migrations/                 Alembic 基线迁移
tests/                      单元与真实 PostgreSQL/Redis 集成测试
```

## 配置

从仓库根 `.env` 读取 `SCHORDER_*` 环境变量。直接依赖在 `pyproject.toml`，锁文件为：

- `requirements.txt`：生产依赖
- `requirements-dev.txt`：测试、lint、类型检查、锁定和安全工具

重新生成锁文件时使用 pip-tools，并通过 `--index-url https://pypi.tuna.tsinghua.edu.cn/simple` 下载。

## 常用命令

```powershell
python ..\..\scripts\dev.py bootstrap
python ..\..\scripts\dev.py migrate
python ..\..\scripts\dev.py migrate --test
python ..\..\scripts\dev.py api
python ..\..\scripts\dev.py integration-test
```

也可以从仓库根使用相同脚本。API 默认监听 `127.0.0.1:8000`，健康检查不依赖对象存储；`/health/ready` 检查 PostgreSQL 与 Redis，公开响应只返回每个依赖的状态，失败诊断写入服务端日志。
