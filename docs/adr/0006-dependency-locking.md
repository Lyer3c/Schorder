# ADR 0006：声明、锁定与依赖来源

- 状态：Accepted
- 日期：2026-12-21

## 背景

项目需要可重复安装、可审计的依赖和适合当前网络的下载路径。仅在 `pyproject.toml` 写范围无法锁定传递依赖；只把版本写死在代码中又会牺牲可升级性。

## 决策

- 后端直接依赖声明在 `apps/api/pyproject.toml`。
- `apps/api/requirements.txt` 和 `requirements-dev.txt` 由 pip-tools 从 pyproject 生成，锁定完整解析结果。
- 前端依赖声明在 `apps/web/package.json`，由 `pnpm-lock.yaml` 锁定。
- Python 安装使用清华 PyPI 镜像作为当前环境的下载源；锁文件仍保留可审计的包名和精确版本。
- 生成文件不手改；升级依赖必须重新生成锁文件并运行验证。

## 后果

- 全新环境可以按脚本复现依赖集合。
- 镜像只是下载通道，不是版本事实源；更换镜像不能改变锁文件中的版本。
- 当前 pip-tools 与 pip 的 hash 功能组合存在兼容问题，M0 先使用精确版本锁定，哈希/SBOM 在后续安全强化切片补齐。
