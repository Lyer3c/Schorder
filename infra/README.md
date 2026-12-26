# 本地开发基础设施

`compose.yaml` 定义 Schorder 的本地开发依赖：

| 服务 | 用途 | 本机端口 |
|---|---|---|
| PostgreSQL 16 | 主库与测试库 | `5432` |
| Redis 7 | 缓存、限流和短期协调 | `6379` |
| RustFS | 本地 S3 兼容对象存储 | API `9000`，控制台 `9001` |
| RustFS init | 一次性创建开发桶 | 无 |

## 启动

从仓库根目录运行：

```powershell
python scripts/dev.py up
```

脚本会启动三个长期服务并执行一次性桶初始化。此时 `docker compose ps -a` 中 `rustfs-init` 显示 `Exited (0)` 是预期结果，不代表服务失败。

查看状态：

```powershell
python scripts/dev.py status
```

停止但保留数据：

```powershell
python scripts/dev.py down
```

彻底删除本地卷属于不可逆操作，当前开发脚本不提供该命令；需要重置时先确认目标卷名称和数据范围。

## 健康与初始化

- PostgreSQL：`pg_isready`，初始化脚本创建 `POSTGRES_TEST_DB`。
- Redis：`redis-cli ping` 返回 `PONG`。
- RustFS：`GET http://127.0.0.1:9000/health`。
- RustFS init：用官方 `rc` 客户端创建 `SCHORDER_S3_BUCKET`，已有同名桶时幂等通过。

## 数据和安全

- 使用名为 `postgres_data`、`redis_data`、`rustfs_data` 的 Docker volume。
- 默认只绑定 `127.0.0.1`，不要将开发端口直接暴露公网。
- `.env` 只用于本地真实值，不进入 Git。
- 修改环境变量不会自动改写已有数据库或对象存储卷。
- Compose 使用官方镜像名称并按 digest 固定；受限网络应配置保留同一 digest 的可信 registry mirror，不要把第三方 mirror 名称写死进项目。

## 镜像固定与升级

- `infra/compose.yaml` 和 `.github/workflows/ci.yml` 的镜像引用统一使用 `name:tag@sha256:<64位>`。
- `python scripts/dev.py check-images` 会检查这两个文件；`verify` 与 CI 都会运行该检查。
- 升级镜像时，先确认目标版本及 digest，再同步修改 Compose、CI 与相关文档，最后运行验证和真实容器启动测试。
