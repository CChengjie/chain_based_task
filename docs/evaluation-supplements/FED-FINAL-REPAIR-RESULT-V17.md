# FED 修复最终实测（v17，2026-10-04）

针对 06 FED 累计评测原来的 **418 FAIL /1790 SKIPPED**，当前冻结版本完整 ref-answer 实测为 **3403 PASS /0 FAIL /0 ERROR /0 SKIPPED，100%**。B 的全部旧功能为 **3368/3368，100%**。两轮自动清理状态均为 0，没有将跳过项或未评测项算作 PASS。

| 测量范围 | PASS | FAIL | ERROR | SKIPPED | NOT_EVALUATED | 比例 |
|---|---:|---:|---:|---:|---:|---|
| 原始完整 ref 基线 | 1185 | 418 | 0 | 1790 | 0 | 全声明 34.92% |
| v17 完整 ref | 3403 | 0 | 0 | 0 | 0 | 全声明 100% |
| v17 B 旧功能范围 | 3368 | 0 | 0 | 0 | 0 | 继承范围 100% |
| v17 B 报告全部记录 | 3376 | 0 | 0 | 0 | 27 | 已选范围 100%；全声明 99.21% |

B 的 3376 PASS 包含 3368 个继承断言、5 个 control 和 3 个 lifecycle；27 个 FED 新增断言没有执行，保留 NOT_EVALUATED。B 此轮是旧功能范围诊断，正式 DAG 总分为空，不能描述成完整 B 所有当前功能都通过。

最终证据：

- ref：`compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004112502-69697-200533316-candidate/`，1979 秒，status PASS，cleanup 0。
- B：`compressed-chains/06_FED-CUMULATIVE/evaluation/evidence/20261004112502-69696-1266924130-candidate/`，1744 秒，cleanup 0。
- 独立算术与范围核算：`FED-FULL-SNAPSHOT-V17-RESULT.json`。
- bundle、声明集合及执行文件核算：`FED-FULL-SNAPSHOT-V17-CONFIG-AUDIT.json`。

核算检查了 3403 个唯一声明与记录集合、无重复、断言摘要、评分分母、适用范围和继承范围；所有 77 项执行/回归文件实际哈希与原 manifest 一致。公开快照中一个清理测试文件的哈希因文件名含 session 被现有规则脱敏，审计明确记录该限制，并重算包含全部原 manifest 哈希的完整 bundle 与运行指纹一致，没有把脱敏值直接认作哈希匹配。build provenance 字段未启用，文件树一致性由 lineage 核验支持。

完整运行安全证据审计：24 个实际观察索引（其中 2 个没有白名单输出）、30 份保存 artifact 的 SHA-256 全部一致；三份 mapper 与三份故障 provider 的安全签名证明完整，拒绝发放凭据的 False 保留，provider 配置恢复成功，两套会话夹具独立清理且资源残留为 0。69 条 HTTP 观察路径不含 query，未发现原始 JWT、私钥或私密 context。审计保存于 `evaluation/evidence/repair-regressions/v17-045/full-safe-observations-audit.json`。

修复内容包括累计 SYS/DATA/CMP/AUT 的会话持久化、鉴权、审计、导入导出与分页、调度、配置边界；FED 的真实 Code/PKCE 身份映射与八项负向拒绝、空闲与绝对会话到期、真实 IdP backchannel logout、浏览器服务器写入观察和导出行为。缺少身份夹具的项已改为本轮自建真实 provider 或独立标准故障 provider，保持实际请求和原判断条件。

长等待修复覆盖健康检查状态锁、数据库 Ping、指标计数器与业务锁分离，以及独立身份/会话部署的有界准备、观察和清理。v16 B 曾真实暴露指标锁导致的健康响应超时；v17 在完整 B/ref 中重新停止和恢复数据库，两条断言均 PASS。清理失败、配置恢复失败或资源残留不再允许相关独立夹具报告 PASS。

新增边界与观察限制按唯一索引 027–045 维护。最终收尾索引为 034（健康 deadline）、035–039（真实身份与会话夹具）、040（安全观察）、041（origin/时间适配）、042（provider 配置恢复）、043（安全证明保存）、044（会话夹具有界清理）、045（健康指标锁）。每份文档关联原 workorder、DAG 和 case；历史失败、中断证据保留，没有追溯改写。

继承关系为 `05/ref-answer = 06/B`、`06/ref-answer = 07/B`；lineage v17 全部 9 个相邻节点文件树核验通过。v16 原始产品树已归档。05 和 06 产品完整 Go 回归及健康请求 race 回归通过；这不替代后继 07–10 的独立行为评测。本次没有 commit。

**范围限制：100% 是当前可执行断言的实测通过率，不能解释为全部 workorder 语义已完成机器验证。** formal DAG 100 分覆盖 49 个 active 节点、113 权重；仍有 720 partial、568 deferred、2 not_applicable。此次没有通过修改这些覆盖标签来提高分数，后续完整语义覆盖仍需要逐节点扩展测试。
