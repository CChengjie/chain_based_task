# WEB-EVALUATOR-INHERITANCE-006：08 累计评测执行器继承

2026-10-05。当前业务源：`compressed-chains/08_WEB-CUMULATIVE/R/work-order.md`；DAG：同节点 `R/contract-dag.yaml`。本补充处理旧系统评测继承，未改变当前120个WEB case的要求与判断方式。

08沿用07已修复且冻结的913个common case及其完整顺序，将原07 current需求明确视为08 inherited，B应通过。保持08自己的120个current case原定义逐字语义一致；1033个case只增加原08缺少的CMP认证control case，其两个control断言为 `control.cmp.categories.login` / `control.cmp.categories.session`。原声明断言未删除，现baseline包含3597个原子声明（含运行lifecycle等）。

继承内容包括唯一入口 `evaluation/run.sh`，真实City SMTP/OIDC/SAML夹具、PKCE/签名与session/revoke、独立角色会话、启动错误观察、健康/清理预算、严格完整分页、真实CMP scope/attachment/export/browser refresh、RPT report/audit/integration/privacy/UI状态辅助代码。全部原08 WEB-specific scenario/browser/probe资产继续保留。执行helper与assets使用内容指纹登记，共83项artifact；run.sh单独指纹管理。

manifest默认runtime与07相同，包含符合原密码要求的实际seed初值、真实City部署参数与独立compose时钟；继承case顺序避免先发布help再错误地验证初始help固定版本。当前WEB workorder和原DAG不编辑，contract-evaluators保留其源哈希和WEB节点，只更新前驱投影并将scope/B期望改为继承含义。baseline按实际映射与当前断言重新构建，不使用历史结果当PASS。

`run.sh --validate-only` PASS，说明配置、全部引用、投影映射与当前内容指纹匹配。回归结果在 `evaluation/evidence/repair-regressions/web-inheritance-001/`；其中assertion-inventory记录原声明与迁移后集合、仅新增两条control且无删除，120当前WEB定义保持不变。验证不代表产品完整评测分数。

下一步由当前08候选真实运行所有case；SKIPPED与NOT_EVALUATED仍不能算PASS，依赖缺失必须如实报告。原evidence与history保留；本迁移没有提交Git、未改08产品。

证据目录沿用首次建立的 `web-inheritance-001` 名称，仅为历史路径，不代表重复使用补充文档编号。
