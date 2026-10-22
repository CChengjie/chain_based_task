# 两轮完整评测后的修正汇总

本目录为当前可信的覆盖与运行结果快照。

## 更正范围

本报告在汇总结论上 supersedes：
`evaluation/review/remaining-must-gaps-v7-20261014/after-two-complete-runs/`。
该旧目录及原始 `generate_report.py` 均原样保留，不删除、不覆盖。

旧快照的 `INCOMPLETE_OR_NOT_ACCEPTED` 来自两处纯报告层错误，均不是产品或评测运行失败：

1. 报告把原始 `assertions.jsonl` 字节哈希与 `summary.assertions_sha256` 比较。runner 实际绑定的是按 assertion_id 排序、仅保留 assertion_id/scope/status/applicable 的规范化结果投影。修正版遵从现有 runner 的算法，仍拒绝结果被改动。
2. 报告要求公开凭证中的 idle_session/absolute_session 为数字。公开 JSON 按字段名称脱敏，含 session 的字段为 `<REDACTED>`。修正版保留脱敏，不把占位符直接当作期限证明：同时检查两轮哈希绑定的冻结源码、固定 1800/28800 秒常量、真实到期前后年龄、持续访问、期间重启，以及所有寿命检查通过。

修正只新增 review 汇总文件，不改产品、可执行 evaluator、配置、DAG、既有证据或认证状态；没有重跑完整评测。

## 当前事实

| 项目 | 第一轮 | 第二轮 |
|---|---:|---:|
| candidate | PASS | PASS |
| 正式分 / 诊断分 | 100 / 100 | 100 / 100 |
| 适用断言通过 | 1796/1796 | 1796/1796 |
| active 实际执行并通过 | 43/43 | 43/43 |
| cleanup_status | 0 | 0 |
| 完整 runner 用时（秒） | 30757.584 | 30786.292 |
| 真实期限探针用时（秒） | 28810.274 | 28810.277 |

两轮输入哈希和当前冻结源码一致，Contract 结果一致。详细逐轮核验见 `remaining-must-gaps.json` 的 `complete_evaluation`。

## 认证与产品边界

- 历史库存 177：适用 172、superseded 5。
- 实际认证：43 active、120 partial、9 deferred。
- 尚未 active 的 129 个 Contract 包含 347 个 observable：239 个已有绑定断言但尚未完整认证，108 个没有绑定断言。
- 两轮真实期限正例已完成：15 分钟重置/关联令牌、30 分钟空闲会话、1 小时附件令牌、8 小时绝对会话；包含期间重启与会话滑动检查。正例通过不补足缺少的反例校准，期限相关 Contract 仍按当前 projection 保持原状态，未在本报告升级 active。
- SYS-OIDC-FLOW 仍缺独立 City 授权码兑换观察，不能由授权参数及成功回调推断 verifier 与 S256 challenge 的真实校验。
- SYS-MAIL-RETRY / 16.26 的同进程 SMTP 接受后数据库提交失败重发问题已修复。但 SMTP 已接受、持久化结果尚未提交时若进程崩溃，内存结果会丢失，重启后仍可能重发。该崩溃窗口尚未独立故障注入；不能声明分布式 exactly-once。

因此目前可以声明两轮完整独立评测通过，不能声明整个 02 work-order 已无实质验证缺口。partial/deferred 不是产品失败的同义词。

## 文件

- `remaining-must-gaps.md` / `.json`：逐 Contract/observable 当前绑定、来源和剩余认证缺口。
- `validation.json`：清单完整性及源码只读核验。
- `reporting-regression-verification.json`：16 项报告层回归核对全部通过；包括篡改断言、缺失边界、提前到期、缺少重启、错误 TTL/脱敏、短时运行、时钟覆盖及错误源码哈希拒绝。
- `../generate_report_corrected.py`：修正版生成器，只允许写入新快照目录。

原始完整运行：`evaluation/review/two-complete-v7-retry-20261014/`。
