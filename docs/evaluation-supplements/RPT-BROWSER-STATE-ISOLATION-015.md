# RPT-BROWSER-STATE-ISOLATION-015：浏览器六状态隔离

补充文件：`compressed-chains/07_RPT-CUMULATIVE/R/work-order.md`，条款 **8.3**。
对应 evaluation 节点：`late-rpt-report-states`；DAG evaluator `LATE-LATE-RPT-REPORT-STATES`；断言 `late-rpt-report-states.outcome.observable`。

六状态测试原先重复使用同一页面。观察到 `loading` 后，之前的延迟 catalogue 请求尚可能继续执行；接着撤销路由、导航并安装下一状态响应，会让旧请求与下一场景交错。完整评测曾在 `empty` DOM 等待超时。初期偶然通过的单次回归不能证明稳定性。

`evaluation/runtime/late/fed_rpt/browser.mjs` 现在为每个状态创建独立页面，共用实际认证的浏览器 context。每个页面在导航前安装它自己的响应路由；必须观察到对应公开 operation 真正被调用，才读取状态 DOM。完成状态断言后有界等待该响应处理结束，再关闭页面。加载状态仍使用原来的延迟响应，不只检查静态 HTML 的初始 loading 字样。

原来的六个 DOM selector、期望文字以及六种输出互不相同的检查均保留：`loading`、`empty`、`validation`、`denied`、`failed`、`completed`。响应仍是原夹具约定的 delay、200 空/非空、422、403、503，没有修改产品或放宽结果。operation/response/navigation/状态等待为 10 秒有界等待，原生 adapter 继续返回 PASS、FAIL 或 BLOCKED；附加 `state_observations` 记录每个实际 DOM 文本与路由观察。

验证使用真实 Go HTTP handler、公开 staff 登录和实际 Chromium，运行正式 adapter，连续 **3 次 PASS**；每次均有六种不同 DOM 文本且六个 operation 都被拦截观察。隔离服务器副本的 `15_rpt_ui.go` 与当前 07 产品文件逐字节一致，其哈希和 adapter 哈希记录在证据中。第一次环境尝试因默认浏览器版本未安装被 BLOCKED；随后显式选择本机已安装的 Chromium，未将环境 BLOCKED 算作 PASS。

证据：[三次原生浏览器结果](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/repair-regressions/rpt-browser-isolation-015/native-three-run-results.json)、[真实 HTTP 与浏览器日志](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/repair-regressions/rpt-browser-isolation-015/native-three-run.log)。这些是有界回归，`coverage_credit:false`，不替代下一次完整 Docker 评测的分数。
