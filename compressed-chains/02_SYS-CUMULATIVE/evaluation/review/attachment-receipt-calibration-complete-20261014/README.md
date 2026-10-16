# 附件回执语义校准（最终冻结版本）

当前冻结 reference 与 evaluator 的五组真实 Docker 校准均完成。整候选源码和 evaluator 快照在每组执行前后保持一致；所有专属 Compose 资源及网络均成功清理。实际源码、变体、探针、校准器、行为回执及 evaluator 快照的哈希保存在每组 `results.json` 和相邻清单中。

| 变体 | 结果 | 证据含义 |
| --- | --- | --- |
| positive | PASS | 12 项回执行为在重启前后全部通过 |
| positive-alternate-route | PASS | 使用不同的已声明同源入口，12 项仍全部通过 |
| wrong-owner | DETECTED | 取消账户绑定后，无会话和其他账户错误获准，被探针判失败 |
| anonymous-requires-session | DETECTED | 错误要求匿名回执必须携带会话，被匿名 bearer 断言判失败 |
| wrong-ttl-early | DETECTED | 新发回执立即到期，被正常使用断言判失败 |

前四组支持 §17.10–17.11 的 bearer / 账户绑定语义。`tools/certify_attachment_receipts.py` 还要求同版本完整运行的所有现有 owned assertions 通过，才会生成可认证记录；它不直接修改 active 状态。

**本目录不证明 §17.9 的真实 3,600 秒到期。** 一小时期限必须由完整长时组在真实到期前后观察；不能以 `expires_at` 字段、立即失效反例或短时测试代替。其 STAGE 前置要求也须独立具备完整证据。

产品适配只接受交付树内的受控能力声明：固定同源路径、GET/POST、JSON 成员映射和受限拒绝状态码。不运行候选 shell，不跟随重定向，不对未能解释的布局判 PASS。
