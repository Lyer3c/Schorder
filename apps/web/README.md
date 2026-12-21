# Schorder Web

React + TypeScript + Vite 单页应用，使用：

- React Router 负责页面路由。
- TanStack Query 管理服务端状态。
- Ant Design 提供应用外壳。
- `openapi-typescript` 生成后端契约类型。
- `openapi-fetch` 提供类型安全的请求客户端。
- Vitest + Testing Library 负责前端测试。

## 开发

```powershell
python ..\..\scripts\dev.py bootstrap
python ..\..\scripts\dev.py web
```

Vite 默认监听 `127.0.0.1:5173`，把 `/health` 等路径代理到 `127.0.0.1:8000`。

## API 契约

后端 OpenAPI 是唯一事实源：

```powershell
python ..\..\scripts\dev.py generate-api
```

该命令先导出 `src/api/openapi.json`，再生成 `src/api/schema.d.ts`。生成文件不手改。

## 验证

```powershell
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```
