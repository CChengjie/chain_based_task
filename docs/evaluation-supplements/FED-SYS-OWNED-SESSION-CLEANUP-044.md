# FED-SYS-OWNED-SESSION-CLEANUP-044

补充文件：06_FED-CUMULATIVE/R/work-order.md 3.12、3.12(a)、3.12(b)，继承 SYS 的会话时限要求。对应 DAG assertion：late-fed-session-idle.outcome、late-fed-session-absolute.outcome。补充对象为 evaluation/runtime/late/fed_rpt/session_driver.py 的独立部署清理；不修改产品契约、公开 HTTP 判据或时间阈值。

## 清理必须实际完成

driver finally 直接调用自身清理函数，同时将同一函数绑定到当前进程的 evaluate.cleanup，覆盖旧 launch 的启动失败路径。清理总预算85秒，命令按剩余预算截断：应用 down 上限45秒、provider down 上限30秒、网络移除上限10秒，各项精确项目 label/网络核查3秒。清理失败后仍在剩余预算内尝试其他自有资源，保留现有部分 launch 追踪和 SIGTERM finally 保证，不修改通用 foundation 文件。

项目必须匹配本轮 sys-pilot 八位随机十六进制编号及对应私有网络。provider 项目必须为该项目加-city，配置路径必须位于其自有 sys-city-runtime 临时目录。app/provider down 均检查返回码。随后读取精确项目 label 下包括已停止容器在内的容器、volume 列表；如有残留，只对读取到的自有资源做救援移除并再次核查。私有网络必须实际不存在；仅明确 network not-found 允许幂等清理，其他 Docker 错误保持失败。

任何超时、非零 down、残留或无法核查均使最终评测结果 FAIL。只有公开 HTTP 断言通过且清理核查通过才能 PASS。输出 cleanup_evidence 仅包括操作名、状态、耗时和残留数量，不输出命令参数、私有配置、stdout/stderr或密码。清理不确定时保留私有provider配置供排查。

## 验证

系统 Python 3.9 的 tools/test_session_owned_cleanup.py 四项通过：成功必须实际核查无残留；provider非零不能PASS；残留不能PASS；超时后继续其他自有资源清理且异常文本不泄漏秘密。

真实独立部署使用当前06候选源码（SHA256 514df62c95a7ada80ec4925e46e9cd59b04ada69f020c126aa1ed5157c21a56b）、真实Keycloak签名登录、保留PostgreSQL并重建应用，idle公开HTTP正例200、负例401。清理用时1.318秒；app/provider全部容器和volume精确label核查为0，私有网络不存在。结果PASS，证据保存于 /tmp/fed-session-cleanup-044-real.json。该证据仅覆盖本次idle与清理，不代表完整评测结果。
