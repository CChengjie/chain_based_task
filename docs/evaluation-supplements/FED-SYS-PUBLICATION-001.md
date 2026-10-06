# FED-SYS-PUBLICATION-001 — 补齐累计 SYS 发布状态与词表

## 来源与对应节点

本次补齐既有 SYS 功能，需求来源为 `specification-first/episodes/C311-REF-SYS/R/work-order.md` 第 13 节及 19.4、19.6–19.11；初始文本直接使用同节点 `annexes/translation-catalogue.json`，初始品牌使用既有 City directory 正式附件。外部服务不提供本地草稿、发布历史或应用词表；这些属于产品自身的持久化状态。

| Evaluation DAG 节点 | 可执行 case | 检查方式 |
| --- | --- | --- |
| COV90-COV90-SYS-PUBLICATION-BRANDING | cov90-sys-publication-branding | Exact：错误码与版本要求；Invariant：公开结果不含 draft；Relational：草稿→预览→发布→历史→回滚 |
| COV90-COV90-SYS-PUBLICATION-CONTENT | cov90-sys-publication-content | Exact：指定内容；Relational：修改草稿不改变公开结果，发布与回滚改变公开状态 |
| COV90-COV90-SYS-PUBLICATION-HELP | cov90-sys-publication-help | Exact：帮助 key/context；Relational：公开帮助实际读取已发布版本；Invariant：语言缺失回退 EN |
| COV90-COV90-SYS-VOCABULARY-ROWS | cov90-sys-vocabulary-rows | Exact：19.4 规定的全部枚举值与顺序；Invariant：保留 FND 原有词表 |

## 实现与补充边界

使用现有本地 JSON 持久化，不伪造外部发布记录。管理员权限先于资源和请求体检查；非管理员 403，未登录 401。初始品牌与内容只有 draft，published=null。帮助沿用已有公开帮助初始状态。预览不改变版本；PATCH 只更新 draft；publish 与 rollback 增加版本并记录实际操作者及时间。所有状态写入沿用 If-Match（缺少 428、过期 409）。重启不会覆盖已有编辑和历史。

新增的测试边界：非法十六进制颜色、不允许的字体、非字符串与未知字段拒绝；两次发布后历史按版本倒序；回滚后保留未发布草稿；历史时间与操作者实际存在；未发布内容不可公开读取；VI 文本为空回退 EN；所有 FND 原有词表仍存在。

这些边界没有扩展业务枚举或外部系统职责。FND 单测原来将词表数量写死为 8，现改为“至少原有 8 项，逐项保留”，因为 SYS 19.4 明确要求累计新增 8 项词表；原有状态值和翻译断言保持。

## 验证与限制

隔离补丁与正式 05/ref-answer、06/ref-answer 均运行 `go test ./... -count=1` 通过；隔离 publication、vocabulary、inherited 子集运行 race 检查通过。这是产品单测证据，不能替代完整 evaluation 分数。补丁已同时应用到 05/ref-answer 和 06/ref-answer；06/B 由统一衔接流程另行同步。

当前 DAG 中上述节点仍标为 partial；本补丁补齐其已有可执行检查所依赖的真实行为，并未声明完成完整 UI、所有译文审阅或所有发布冲突场景。最后通过率需要以正式完整 evaluation 为准。
