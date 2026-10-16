# 02 SYS 本轮修复与验收结果

截至 2026-10-15，当前 reference 已完成两轮独立、真实时长的 candidate 评测，两轮均为 **PASS，正式分数及断言诊断分数均为 100/100**。已完整认证的 active Contract 从本轮开始的 0 个增加到 43 个。

**本轮达到了当前评测的满分目标，但尚未达到整个 work-order 无缺口的目标。** 仍有 120 个 partial、9 个 deferred；另有 SMTP 接受邮件后、数据库提交前发生进程崩溃时可能重复发送的产品限制。不能用当前 100 分宣称全部 MUST 已完成。

| 核对项 | 第一轮 | 第二轮 |
| --- | --- | --- |
| candidate 状态 | PASS | PASS |
| 正式分数 / 诊断分数 | 100 / 100 | 100 / 100 |
| 适用断言通过 | 1796 / 1796 | 1796 / 1796 |
| active 实际执行并通过 | 43 / 43 | 43 / 43 |
| failed / blocked Contract | 0 / 0 | 0 / 0 |
| 真实期限观察通过 | 50 / 50 | 50 / 50 |
| 期限探针实际耗时 | 28810.274 秒 | 28810.277 秒 |
| 完整轮次耗时（含 wrapper） | 30757.584 秒 | 30786.292 秒 |
| cleanup_status | 0 | 0 |
| 产品、evaluator、冻结输入 | 未变 | 未变 |

两轮串行合计约 17 小时 5 分 44 秒。覆盖真实 15 分钟重置/关联令牌、30 分钟空闲会话、1 小时附件令牌及 8 小时绝对会话期限，包含期限前后观察和期间重启；没有缩短期限或修改产品时钟。两轮稳定 Contract 结果一致。独立审计还核对了原始断言记录、规范化摘要和 1198 个冻结输入，并确认两轮自有容器、网络、卷及运行进程均已退出或清理。构建镜像和缓存仍保留，不属于运行资源清理证明。

- [第一轮原始评测报告](../two-complete-v7-retry-20261014/round-1/20261014143803-16680-1750913203-candidate/report.md)
- [第二轮原始评测报告](../two-complete-v7-retry-20261014/round-2/20261014231040-31522-102826947-candidate/report.md)
- [两轮汇总](../two-complete-v7-retry-20261014/results.json)
- [独立两轮审计：59 项检查通过](../final-two-round-audit-v7-20261015.json)

本轮主要交付包括：

- 补齐 02 的原始 runtime、annexes、来源哈希和 B 当前系统说明；重建条款映射，区分适用义务与被 02 明确替代的历史义务。
- 修复 evaluator 的保密扫描、继承规则、观察绑定、City 服务上下文和错误分类；加入受控 Go 测试、真实 City 服务、配置/发布/身份/附件/网络/退出/期限探针及进度输出。
- 增量修复 reference 的持久化、启动和关闭、账户与授权、内容发布与版本、身份联邦、邮件记录、审计和附件能力。按已确认边界接受并规范化 APP_BASE_URL 根斜线，并提供正式附件令牌查询能力，下载授权保持独立。
- 通过正例、针对性错误变体、允许的实现差异和前置依赖检查认证 active；没有仅凭 reference 通过断言就直接修改覆盖状态。

实现与逐条记录见 [产品需求对照表](../../../ref-answer/customer-system/REQUIREMENT-CHECKLIST.md)、[条款验证台账](../requirement-validation-ledger.json)、[认证证据](../contract-calibration.json) 和 [认证合并来源](../calibration-assembly-v7-20261014.json)。

当前历史库存为 177 个 Contract，其中 172 个适用，5 个 superseded 保留历史身份且不计分。

| 适用覆盖状态 | 数量 | 权重 | 含义 |
| --- | ---: | ---: | --- |
| active | 43 | 86 | 已满足完整认证条件，本次全部执行并通过 |
| partial | 120 | 273 | 可能已有运行断言，但尚未完成整个 Contract 的证据认证 |
| deferred | 9 | 19 | 仍缺足够可执行验证 |
| 合计 | 172 | 378 | 适用需求库存，不等于已完整验证库存 |

因此 `43/43 evaluator coverage` 表示 active 集合全部执行，不表示 172 个适用 Contract 全部验证。1796 条断言也包含 partial 的局部观察；不能理解为其他需求完全没测，也不能将局部通过解释成完整合规。

[最终逐项缺口清单](../remaining-must-gaps-v7-20261014/after-two-complete-runs-verified/remaining-must-gaps.md) 列明 129 个未 active Contract 的 347 个未认证 observable，其中 239 个已有绑定断言，108 个没有绑定断言。主要缺口包括完整角色/范围矩阵、OIDC/SAML 拒绝及原子性、独立 City OIDC code redemption 与匹配 PKCE verifier 的观察、持久化和允许的不同数据库布局、审计/导出范围，以及首次预置健康门禁等。真实期限已运行通过，但尚未因此自动完成相关 Contract 的全部反例校准。

缺口报告的首次汇总误将规范化断言摘要当作文件哈希，并误读了公开证据中被脱敏的期限字段。这两个报告层错误已修正，经 16 项回归校验通过；旧快照原样保留，未修改任何评测成绩或冻结输入。请以 [verified 版本及修正说明](../remaining-must-gaps-v7-20261014/after-two-complete-runs-verified/README.md) 为准。

明确的产品限制是：SMTP 已接受邮件、但终态数据库事务尚未提交时如果进程崩溃，重启可能重新发送。已修复并通过回归的是同一进程内保存终态失败后的重复发送；该修复不保证跨进程崩溃窗口，不能据此完整认证 16.26。见 [复现、修复及剩余边界](../mail-commit-recovery-20261014/README.md)。

验证记录：真实 PostgreSQL 和要求 STARTTLS/AUTH 的 Mailpit 环境下，产品 Go 测试 73 项、race 测试 73 项均通过且零跳过；evaluator 工具测试 305 项、runtime 测试 23 项通过；DAG 审计与 `bash ./run.sh --validate-only` 通过。见 [冻结时验证清单](../runtime-freeze-v7-20261014/freeze.json)、[Go/race 回归记录](../mail-commit-recovery-20261014/after-validation.json)、[DAG 审计](../dag-audit-certified-v7-20261014.json) 和 [评测配置校验](../pre-full-v7-validation-20261014.log)。冻结时文件中的 pending 标记描述当时状态，现以本报告及上述两轮原始结果补充，旧文件未被改写。

此前还有一次依赖下载返回 EOF 的 INFRA_ERROR 尝试。该次 Go 测试未开始，不属于产品测试失败，也未计入两个有效轮次。原记录和环境恢复证明完整保留：[原尝试](../two-complete-v7-20261014/results.json)、[恢复决策](../dependency-recovery-v7-20261014/decision.json)。恢复期间产品与 evaluator 哈希未变。

原始任务备份用于核对本轮保护边界：01 的 171 个非 evidence 文件、02 B 产品的 20 个文件及 02 work-order 均与任务初始快照一致；02 B 仍逐文件等于当前 01 reference。原快照不含历史 evidence 和 03 以后阶段的完整初始清单，因此不声称对这些范围已有从任务起点到现在的独立哈希证明。工作树原有改动保留，没有提交、推送或更新 PR，也没有以 `--release` 作为验收入口。

详见 [最终范围、映射与文件保护审计](../final-scope-protection-v7-20261015.json)。该审计再次通过严格 projection 校验，确认 43 个 active 与认证库存完全一致，且其有效前置依赖没有认证缺口。

当前产品树 SHA-256 为 `6417eacd5b8aadeeec1393e9bbc326d52320b77806ed1cd44f01f873777044f9`；可执行 evaluator 为 `e5ecba452f50cc4efc9b1248af10f1f744d67625be983912962969ba1e9a8163`。后续修改若改变这些输入，不能直接复用本次结果作为新版本成绩。
