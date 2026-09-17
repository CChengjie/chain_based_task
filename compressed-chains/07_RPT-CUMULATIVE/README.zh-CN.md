# RPT-CUMULATIVE

本包验证报表的筛选、导出、对象存储和邮件分发。`B/` 保留已有系统但不提供 RPT 增量；`ref-answer/` 在其上加入报表行为。

运行 API 验证：`node evaluation/run-playwright.mjs`。运行外部集成验证：`node evaluation/run-external-integration.mjs`。运行浏览器验证：`node evaluation/run-ui-playwright.mjs`。

`evaluation/` 保存需求条款、检查流程、预期结果、可执行脚本和中文报告；`artifacts/` 保存最近一次脚本结果。
