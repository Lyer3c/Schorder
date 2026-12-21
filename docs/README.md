# Schorder 文档

文档按事实类型分层，避免把产品规则、工程约定和临时操作记录混在一处。

| 目录 | 回答的问题 |
|---|---|
| `architecture/overview.md` | 系统由什么组成，请求如何穿过各层 |
| `architecture/module-ownership.md` | 每类代码归谁所有，谁不能拥有什么 |
| `development/task-routing.md` | 改一个需求时先找哪个文件、跑什么验证 |
| `security/threat-model.md` | 当前信任边界、控制、残余风险和后续缺口 |
| `adr/` | 已经确定、需要保留理由的架构决策 |

当前是 M0 工程底座文档。登录、商品、订单和支付规则在后续里程碑补充；在对应功能和威胁评估完成前，不应把本地 API 暴露到公网。
