# FED-SYS-CMP-FIXTURE-CONTRACT-015

状态（2026-10-04）：已窄合并，05/06完整Go测试与配置验证通过；正在重跑受影响case。补丁前完整成绩保留为历史快照，不作为修改后版本分数。

本索引补充已有 work order 的评测边界，不增加产品需求。适用累计节点 05 AUT、06 FED。

## SYS 版本基线与共享夹具顺序

来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 13.7、13.11、13.15、13.17–13.18、13.38；`specification-first/episodes/C311-REF-DATA/R/work-order.md` 6.6。

`cov90-sys-publication-branding`、`cov90-sys-publication-content`、`cov90-sys-publication-help` 分别对应 DAG `COV90-COV90-SYS-PUBLICATION-BRANDING`、`COV90-COV90-SYS-PUBLICATION-CONTENT`、`COV90-COV90-SYS-PUBLICATION-HELP`。

DATA 要求成功修改推进资源版本；SYS 发布、回滚使用当前版本并准确增加 1。评测先 PATCH，再 GET 捕获当前 draft 版本，用该值验证 preview_version 和发送 publish If-Match；第二轮 PATCH 同样重新读取当前版本。不能拿 PATCH 前的版本发布，也不能要求所有普通修改恰好增加 1。保持缺失 If-Match、过期版本拒绝、无修改、已发布状态隔离和回滚关系断言。

`cov90-sys-bridge-help-lifecycle` 对应 DAG `COV90-COV90-SYS-BRIDGE-HELP-LIFECYCLE`，检查所有目录 help 的初始 version=1 与翻译，然后逐个完整发布、历史与回滚。该 case 在共享实例上的直接 help 修改 case 前执行，避免前一个 case 的合法修改被误判为初始化错误。初始版本和翻译断言保持严格。筛选重跑时同样需要干净实例。

## CMP 列表 envelope

来源：`specification-first/episodes/C311-REF-CMP/R/work-order.md` 10.2、10.4、10.7、10.15；`annexes/integration-boundary.md` 7.10。

case `cmp-record-lifecycle-and-concurrency`、assertion `cmp.records.list-envelope`、DAG contract `CMP-RECORD-LIST-SHAPE`：`items` 是数组，`applied_filters` 是数组，`total_count` 是数字，`sort` 是字符串，`next_page_token` 字段必须存在且为字符串或 null。

业务边界：有下一页时为不透明字符串；无下一页时允许空字符串或 null，因为 CMP 对终页标记未固定一种具体表示。DATA 6.24 的 null 终页规则受 6.22 的适用范围约束，不能直接扩张到 CMP 新列表。此处 Alternative/Invariant 仅允许两种合法终页表示，不允许数字、布尔、对象或缺失字段。
