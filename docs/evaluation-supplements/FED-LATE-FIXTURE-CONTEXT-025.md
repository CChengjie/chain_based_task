# FED-LATE-FIXTURE-CONTEXT-025

> 当前状态更新：索引028已实现真实CMP record下载artifact并接入 `late-fed-export-current-scope`；下文原未绑定/阻塞描述及其测试记录属于接口增加前的历史状态。当前边界见 [FED-CMP-RECORD-EXPORT-SCOPE-028.md](FED-CMP-RECORD-EXPORT-SCOPE-028.md)。

补充来源：`compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 2.3–2.5、4.3–4.6、5.2–5.3 的评测夹具接入规则；延续索引018的 CMP 观察切片，不增加新的产品要求。

对应 case/DAG：`late-fed-scope-discovery` / `LATE-LATE-FED-SCOPE-DISCOVERY`，`late-fed-attachment-current-permission` / `LATE-LATE-FED-ATTACHMENT-CURRENT-PERMISSION`。

每个 late case 都会创建新的运行 context。因此不能只在 audit secrecy case 中生成并绑定 EVAL_LATE_BINDINGS，再假定其他 case 自动继承。runner 必须在需要这些夹具的 case 中单独运行真实公开接口 provisioning，并把生成文件明确注入当前 case context。每次随机 namespace 和独立 module 避免上一次撤销权限污染下一次 case。

当用户已指定 EVAL_LATE_BINDINGS 时保留其绑定文件；自动 provisioning 的请求方法、路径、状态、响应 SHA256 与覆盖限制作为 provenance 保留到 evidence/requests，且 `coverage_credit:false`。不把绑定成功当成产品断言通过。

若真实产品登录、记录或附件前置失败，记录真实前置原因；不只显示缺少配置，不填模拟结果。接口与判断条件保持索引018的真实 scope/attachment 请求和精确 HTTP 状态。

范围限制：这些 case 只观察 CMP record creator scope 与 CMP current-parent attachment 权限，不认证全部 FED 路径覆盖。record scope export 未绑定真实导出接口，继续保持阻塞。
