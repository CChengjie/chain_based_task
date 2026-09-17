# FND Playwright 验证说明

五个原节点的 `playwright.md` 已逐份保存在 `nodes/C311-REF-FND-01..05/`。它们目前是验证设计文档，不是可执行脚本。

FND-01 和 FND-02 主要验证 Compose 启动、`/healthz`、运行时配置、迁移和重启持久化；FND-03 验证配置缺失、秘密不泄露和基线认证；FND-04 验证迁移重复执行、审计字段和 `VERSION_CONFLICT`；FND-05 在公共产品面出现后验证词汇一致性、三语支持、英文回退和帮助键。

在 ref-answer 物化前，不应运行或报告 Playwright PASS。
