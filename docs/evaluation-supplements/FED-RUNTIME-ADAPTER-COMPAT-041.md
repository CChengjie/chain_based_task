# FED-RUNTIME-ADAPTER-COMPAT-041

补充文件：`compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 3.4(b)、3.5、3.6、3.11(a,b)，以及 `specification-first/episodes/C311-REF-SYS/R/work-order.md` 9.9–9.10 的会话 idle、absolute 超时契约。对应 DAG/case：LATE-LATE-FED-INVALID-MISSING-CLAIM、LATE-LATE-FED-INVALID-INVALID-AUDIENCE、LATE-LATE-FED-INVALID-DISALLOWED-ACTOR，以及 LATE-LATE-FED-SESSION-IDLE、LATE-LATE-FED-SESSION-ABSOLUTE；case 为上述 ID 去掉 LATE- 前缀并转小写。

v16 定向评测发现三条真实 mapper case 在变更前读取不存在的 APP_BASE_URL；现在直接传入正式 runner 的实际产品 origin，仅允许无凭据、query、fragment 的 HTTP origin。真实 provider 单字段变异、JWT 验签、拒绝会话与账户不变关系均保留。缺失 origin 仍阻断。

Docker StartedAt 使用纳秒 RFC3339，本机 Python 3.9 直接解析失败。会话驱动复用已有严格 RFC3339 解析器归一 UTC；anchor 纳秒向下截至微秒，使 elapsed 上界保守增加不足一微秒，未放宽任何超时断言。驱动生成时钟最多六位小数且无损；无时区和非法时间继续拒绝。

v16 诊断证据 20261004101601-89886-150883704-candidate 保留：11 PASS、5 FAIL、3387 NOT_EVALUATED、0 SKIPPED，cleanup 0；该结果不是完整评分。兼容修复后的实测另记，不能将本机回归当作真实产品通过。
