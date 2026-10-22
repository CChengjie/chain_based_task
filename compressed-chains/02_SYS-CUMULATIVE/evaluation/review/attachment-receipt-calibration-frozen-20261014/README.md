# 附件回执短时行为校准

本目录记录当前 reference（整树 SHA-256 `a314d15b3c95e4ebe343c0cbaedea11552767120278f6fe7683f84ae5539090f`）的真实 Docker 校准。每组使用独立临时源码副本、Compose project、PostgreSQL 命名卷和网络；四组资源均已成功清理。

| 变体 | 结果 | 观察 |
| --- | --- | --- |
| positive | PASS | 12 项全部通过，覆盖匿名 bearer、带会话 bearer、同账户、无会话、其他账户、未知回执，并在重启后重复 |
| positive-alternate-route | PASS | 将正式回执入口改为另一个声明的同源 URL，全部 12 项仍通过 |
| wrong-owner | DETECTED | 暂时去掉回执账户限制，无会话和其他账户两类断言在重启前后均失败 |
| wrong-ttl-early | DETECTED | 暂时使新回执立即过期，新回执无法正常使用，被行为探针发现 |

`results.json` 和每组的 `results.json` 绑定执行时的探针、校准脚本、原始完整源码树、变体完整源码树和行为回执。`executed-probe.py`、`executed-calibrator.py` 保存实际执行版本。源码变更只存在于临时副本，未改 B 或 reference。

这些结果仅证明短时使用、账户约束及重启保持；**不能证明 3,600 秒到期**。正式长时组使用相互独立的匿名和有主账户附件，在真实一小时到期前后分别观察，并在期间重启。账户在最终观察前重新登录，防止 30 分钟会话空闲期限干扰附件期限。正例不缩短 TTL，也不修改产品时钟。

候选者适配仅接受交付树内 `API-CAPABILITIES.json` 的固定同源 GET/POST 路径、JSON 成员映射和受限拒绝状态码。探针不执行候选 shell，不跟随重定向。未声明或无法解释的表示会产生明确探针错误，不能作为产品 PASS。

之前目录 `attachment-receipt-calibration-20261014`（一次变体定位不唯一）和 `attachment-receipt-calibration-final-20261014`（旧探针哈希）保留作过程记录，不用于认证当前探针。
