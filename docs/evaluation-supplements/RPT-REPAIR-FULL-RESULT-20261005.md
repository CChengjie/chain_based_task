# 07 RPT 修复与完整测量记录

**状态：2026-10-05，最终完整累计 evaluation 已通过：3464 PASS / 0 FAIL / 10 SKIPPED，3464/3474 = 99.71%，超过整包95%目标。** 本节点新增断言为61/71 = 85.92%，仍有10项未测，不能称新增范围达到95%或全部workorder语义验证完成。独立核算已检查完整声明、冻结配置、83份执行文件指纹、证据摘要和资源清理；全部九组相邻ref/B文件树关系一致，07 ref-answer等于08 B。

工作目录：`compressed-chains/07_RPT-CUMULATIVE`。来源：本节点 `R/work-order.md`，SHA-256 `2c58d223083c5cb6a097ea364deacfae5f8237225072f3922d288a8f1bb461c1`；`specification-first/episodes/C311-REF-RPT/R/work-order.md` 内容哈希一致。仍保留唯一执行入口 `evaluation/run.sh`。

## 最终测量

| 范围 | 当前状态 | 最终结果 |
| --- | --- | --- |
| 07 ref-answer 的全部声明 | 完整运行，状态PASS，耗时2541秒 | 3464 PASS、10 SKIPPED、0 FAIL；99.71% |
| 07 ref-answer 的继承旧功能 | 同一完整运行 | 3395/3395 PASS；100% |
| 07 ref-answer 的新增RPT断言 | 同一完整运行 | 61 PASS、10 SKIPPED；85.92% |
| 07 B 的旧系统功能 | 继承范围诊断；新增RPT不计PASS | 3393 PASS、2 FAIL；3393/3395 = 99.94% |
| B重复调度单独重测 | 原版本、原断言不变；不拼接上轮成绩 | 17相关断言PASS；其中10个继承断言PASS |
| 源码/执行文件及声明指纹 | 完整声明3474唯一、配置冻结一致、83执行文件哈希一致 | 独立核算通过 |
| 应用、夹具、子部署清理 | ref、B、B定向重测 | cleanup_status均为0 |
| 相邻 ref-answer/B 文件树关系 | 最终验证全部九组一致，lineage v18 | 07 ref-answer等于08 B；字节一致不代替行为执行 |

最终ref证据：[完整summary](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173607-82716-110595772-candidate/summary.json)、[断言清单](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173607-82716-110595772-candidate/assertions.jsonl)。B证据：[继承范围summary](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173609-82889-1428823489-candidate/summary.json)、[调度定向重测](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004181224-97496-135573396-candidate/summary.json)。[独立冻结审计](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/review/rpt-final-frozen-audit-20261004.json)；[B重测审计](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/review/rpt-B-repeating-diagnostic-audit-20261004.json)。B两项失败是观测窗口跨入下一合法分钟调度周期，见补充016；原失败记录保持不变。

评测的**全声明分母是 3474 个断言**。最终报告应以 `PASS / 3474` 展示 ref-answer 全声明通过率；SKIPPED、ERROR、NOT_EVALUATED 不进入 PASS 分子，不能仅用已适用或已执行断言计算一个更高比例并作为完整结果。

历史完整运行 `20261004164320-44377-597026751-candidate` 的声明统计为 **3432 PASS / 15 FAIL / 27 SKIPPED**，`3432/3474 = 98.79%`；运行状态为 `CANDIDATE_FAIL`。其 `assertion_score=99.56` 仅使用已适用断言分母3447，不是全声明比例。14个FAIL来自audit分页未达到终止游标，另1个为UI六状态等待；17个集成SKIP来自准备阶段登录前访问未建立的credential。以上问题按014/015修复，历史证据原样保留，不能改成修后PASS。

最新诊断 `20261004173153-70091-3118221990-candidate` 已覆盖本节点全部71个声明：**61 PASS / 0 FAIL / 10 SKIPPED，85.92%**；另外3个生命周期启动断言PASS，所以summary显示64个passed_assertions。其状态为 `DIAGNOSTIC_NOT_FULL_EVIDENCE`，`score=null`。诊断仅运行本节点，无法确认当前继承功能、完整包分数或全生命周期；不能把10个SKIP排除后称100%。[诊断声明证据](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173153-70091-3118221990-candidate/assertions.jsonl)。

**formal DAG 分数是另一个口径。** 当前 DAG 为 49 active、788 partial、568 deferred、4 not_applicable；49 active 全属于继承范围，active 总权重113。formal 分数只反映该 active 范围，不能代表3474个声明，也不能把其高分理解为全部 workorder 语义完整验证。partial/deferred 的状态和限制仍须保留。

## 已实现的产品修复

07 ref-answer 已接续06最新累计实现，补充独立RPT模块；没有沿用旧“Reports are not available”空壳作为本节点实现。

- 报告定义支持真实创建、保存、列表和查询，实体为已有 accounts/audit-events；保留不透明id和创建者归属。20列、1分组、3排序上限由服务端执行，非法定义不持久化。
- 报告运行重新读取当前角色及 department/district scope；支持日期与词汇过滤、确定性排序与分组排列。分享同时核对已存在记录和声明的有效权限范围，撤销角色后下一次请求重新授权。
- JSON/UTF-8 RFC4180/CRLF CSV 导出固定实际snapshot成员后才写审计，防止新导出审计反过来改变本次成员。
- 真实浏览器页面连接服务端catalogue/builder/save/run/export；保存后服务端查询及reload证明已提交。loading/empty/validation/denied/failed/completed有不同DOM状态；模拟响应转换仅证明UI状态呈现。
- audit 单事件读取应用当前权限及scope，PATCH/DELETE拒绝且不改写底层事件；source_channel支持typed及named过滤。删除后的历史内部key/email引用公开投影为tombstone，保留原immutable存储。
- 确认删除撤销密码、reset token、session和角色，匿名化当前profile，保留原opaque账户id、记录、审计及随机tombstone引用。保留provider binding，拒绝原signed subject再次登录；另一个signed subject与管理员本地重建也不得覆盖已删除内部key。
- 新集成client通过真实provider签名token、当前registry grants和scope账户授权；支持entity相关typed过滤与固定错误码。cursor绑定当前权限及全部过滤条件，scope变更后拒绝旧cursor。旧供应client没有新增scope metadata时保留其既有deployment-wide权限；新注册client必须指定live scope账户。
- contact export采用保守验证来源：真实FED验证建立的identity binding、active、opt-out=false及当前manager scope；仅email非空不证明验证。

## 已完成的回归，不是完整分数

最新产品 `go test ./...` 已通过，耗时37.077秒，包含公开报告、live scope、privacy、typed export、authority-bound cursor及删除身份key碰撞回归。OIDC身份回归执行实际HTTP Code/PKCE、RSA签名/JWKS、公开确认删除、另一个subject、原subject与管理员重建拒绝。

[原生报告回归结果](../../compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/repair-regressions/rpt-real-fixtures-004/report-native-results.json) 实际包含 **16 个唯一原生scenario，全部PASS**，243条准备观察均 `coverage_credit:false`。报告case清单另含独立UI case，共17项；该16项文件没有证明UI已通过。独立UI最终原生结果保存在同目录 `ui-native-final-result.json`，初始失败日志继续保留。以上均为有界回归，不替代本次完整Docker/PostgreSQL/Keycloak评测。

审计夹具回归与执行器回归同样独立保留：真实causal event与字段表示映射不会接受预生成PASS或直接注入audit行。身份变更fixture已改用每case独立账户；seed admin/manager不再被identifier变更污染。历史受污染诊断的后续401不得作为最终产品失败原因或最终未测清单。

## 最新诊断的10项未测与恢复条件

以下清单逐项来自最新诊断 `20261004173153-70091-3118221990-candidate`，每项是1个声明，均实际记录 `SKIPPED / BLOCKED_BY_FIXTURE`。下面的原因类型用于区分缺少真实可观察夹具与条件契约尚未明确；不改动机器状态，不将SKIP算作PASS，也不据此证明产品未实现。前7个audit family的3.7要求须确认对应供应事件确实存在，不能用相似事件或直接注入audit行代替。

| Case / DAG后缀 | workorder | 原因类型与恢复测试的具体条件 | 该诊断请求证据 |
| --- | --- | --- | --- |
| `late-rpt-audit-filter-source_channel` / `AUDIT-FILTER-SOURCE_CHANNEL` | 3.5 | 缺真实异渠道正负分区；HTTP准备事件均为api。需在同一实际部署通过真实CLI等第二渠道产生事件，再验证筛选包含匹配成员、排除另一渠道，不能改写事件channel。 | `requests/late-case-9.json` |
| `late-rpt-audit-family-status_transition` / `AUDIT-FAMILY-STATUS_TRANSITION` | 3.7 | 缺已供应status transition的独立causal绑定；需真实可迁移业务记录、合法迁移操作与新增同entity审计事件。普通profile/record update不代替。 | `requests/late-case-14.json` |
| `late-rpt-audit-family-assignment` / `AUDIT-FAMILY-ASSIGNMENT` | 3.7 | 缺真实assignment causal绑定；需合法资源、可授权assignee及真实分配操作，观察新事件ID及相应家族。 | `requests/late-case-15.json` |
| `late-rpt-audit-family-collaborator_change` / `AUDIT-FAMILY-COLLABORATOR_CHANGE` | 3.7 | 缺真实collaborator改变绑定；需可授权协作者与资源，真实增删关联后观察对应审计。 | `requests/late-case-16.json` |
| `late-rpt-audit-family-workflow_execution` / `AUDIT-FAMILY-WORKFLOW_EXECUTION` | 3.7 | 缺真实execution causal绑定；需合法run-as、激活工作流和真实触发，等待有界终态并对应新执行审计；激活或定义更新事件不代替执行。 | `requests/late-case-23.json` |
| `late-rpt-audit-family-identity_link` / `AUDIT-FAMILY-IDENTITY_LINK` | 3.7 | 缺真实验证身份与link确认绑定；需真实provider签名身份、独立账户、明确link确认操作以及对应新增审计，不用普通FED登录代替link。 | `requests/late-case-24.json` |
| `late-rpt-audit-family-password_reset` / `AUDIT-FAMILY-PASSWORD_RESET` | 3.7 | 缺独立真实reset causal绑定；需独立账户、实际reset请求、从真实邮件捕获合法一次性token、成功完成重置后观察新审计，不能仅用请求接受事件代替完成。 | `requests/late-case-26.json` |
| `late-rpt-audit-family-origin_class_override` / `AUDIT-FAMILY-ORIGIN_CLASS_OVERRIDE` | 3.7 | 缺对应已供应origin-class override模型与causal操作绑定；先确认适用实体及权限，再真实覆盖并观察对应新审计，不能将channel/profile普通变化当作override。 | `requests/late-case-27.json` |
| `late-rpt-contact-export` / `CONTACT-EXPORT` | 5.3–5.5 | 缺完整eligibility/scope夹具分区；需真实验证且opted-in的域内正例，以及未验证、opted-out、外域负例，通过公开接口验证五列CSV精确成员与编码。实现的保守过滤及空结果不能证明本case通过。 | `requests/late-case-44.json` |
| `late-rpt-retention` / `RETENTION` | 7.1 | 条件契约/供应模型未明确且缺真实闭单夹具；先确认当前供应实体受七年规则治理，再用实际closure、history/audit及闭单起算的七个日历年retention_until完成关系断言。不得伪造closed_at或自动改为不适用。 | `requests/late-case-63.json` |

上表DAG完整ID均加前缀 `LATE-LATE-RPT-`。本轮password_reset和origin override确实有独立未绑定记录，区别于早期受seed身份污染的诊断：这里的SKIP原因是binding缺失，而非从旧401推断的产品失败。10项当前未测保持在全声明分母中。恢复条件还需要独立补充供应模型/夹具绑定并实际运行；本文没有将这些条件登记为已完成。

## 补充文档索引

以下均补充本节点当前workorder，保留原matcher及判定契约；执行器记录不额外产生业务覆盖信用。

| 唯一编号及文档 | workorder条款 | DAG/case对应 |
| --- | --- | --- |
| [001 执行器继承](RPT-EVALUATOR-INHERITANCE-001.md) | 01–06累计来源；07的1.2、2、10执行边界 | 继承SYS/DATA/CMP/AUT/FED族，无新业务断言 |
| [002 公开报告契约](RPT-PUBLIC-CONTRACT-002.md) | 4.1–4.12、5.1–5.2、5.6、8.1–8.2 | DEFINITION、REPORT、CSV、EXPORT-AUDIT-SNAPSHOT |
| [003 报告UI](RPT-REPORT-UI-003.md) | 4.1–4.12、8.1–8.3、8.5 | CATALOGUE、BUILDER、STATES、SERVER-AUTHORITY、ROUNDTRIP |
| [004 原生报告夹具](RPT-REAL-FIXTURES-004.md) | 4.1–4.12、5.1–5.2、5.6、8.1–8.2 | 16个原生报告scenario，另有独立UI case |
| [005 隐私与联系方式](RPT-PRIVACY-CONTRACT-005.md) | 5.3–5.6、7.2–7.5、8.4–8.5；7.1条件限制 | CONTACT-EXPORT、ACCOUNT-DELETE、SERVER-AUTHORITY、RETENTION限制 |
| [006 causal审计夹具](RPT-AUDIT-FIXTURES-006.md) | 2.5、2.10、3.1–3.7 | AUDIT-SHAPE、MANAGER、ADMIN、FILTER、IMMUTABLE、FAMILY |
| [007 审计公开契约](RPT-AUDIT-CONTRACT-007.md) | 2.5、2.10、3.1–3.6、7.4 | AUDIT-IMMUTABLE、FILTER-SOURCE_CHANNEL、ACCOUNT-DELETE |
| [008 审计字段表示](RPT-AUDIT-REPRESENTATION-008.md) | 3.2 | AUDIT-SHAPE，精确真实event_type与before/after表示 |
| [009 集成导出](RPT-INTEGRATION-CONTRACT-009.md) | 6.1–6.11 | INTEGRATION全部场景 |
| [010 完整分页观察](RPT-PAGED-OBSERVATION-010.md) | 3.3–3.6、6.4–6.7 | AUDIT分页成员、INTEGRATION ID关系 |
| [011 启动失败记录](RPT-RUNNER-EARLY-FAILURE-011.md) | 无新增业务条款 | 无新DAG/assertion；保持INFRA_ERROR与诊断null分数 |
| [012 真实集成/隐私/UI夹具](RPT-REAL-FIXTURES-012.md) | 5.3–5.5、6.1–6.11、7.2–7.5、8.3–8.5 | INTEGRATION、ACCOUNT-DELETE、SERVER-AUTHORITY、REPORT-STATES；未绑定条件单独保留 |
| [013 累计状态隔离](RPT-CUMULATIVE-STATE-ISOLATION-013.md) | 1.2、2、10；继承SYS密码/发布/持久化及AUT模型前置 | SYS rollback/help/changed-state-persistence、AUT module/deleted-action；不放宽断言 |
| [014 完整分页与集成准备](RPT-PAGED-INTEGRATION-FIXTURES-014.md) | 3.2–3.7、6.1–6.11 | AUDIT全分页/FAMILY、INTEGRATION真实登录；仍要求终止游标与真实credential |
| [015 浏览器六状态隔离](RPT-BROWSER-STATE-ISOLATION-015.md) | 8.3 | REPORT-STATES；共享认证、独立页面、六DOM/文字/不同输出断言 |
| [016 重复调度观察窗口](RPT-REPEATING-WINDOW-016.md) | 1.2；继承AUT 11.3、11.5、11.6 | cov90-aut-repeating-coalescing；保留失败和独立重测，不合并分数 |

## 结果解释仍需保留的限制

mail.created证明接受入队与该事件审计存在，不单独证明SMTP送达，也不认证RPT 2.5要求的所有日志/响应/audit/delivery notes均无mail body。独立审计指出继承SYS mail-delivery响应仍有text_body/html_body字段；当前email_send原生case不观察这个全域保密边界，因此不能以其PASS宣称该要求完整满足。此为冻结产品的已知观察/契约限制，完整断言通过率不消除该限制。独立源码核查未发现工作流执行终态对应的审计追加；workflow_execution恢复验证还需核查并补齐产品的真实执行审计，不能仅添加fixture就宣称通过。manager self-attributed与foreign事件分区不证明所有部门人员的全部事件。UI响应拦截不证明后端故障处理或provider可用性。静态重启验证索引不等于完整持久化生命周期通过。新增边界、组件测试与准备成功均不替代当前完整execution evidence。

最终完整累计包达到99.71%，但本节点61/71仅85.92%；不能将累计包高通过率说成本节点已达到95%，更不能宣称workorder全部partial/deferred语义认证完成。summary的assertion_score=100只反映已适用的3464项；formal DAG score=100只反映49个active节点，均不能代替包含10个SKIP的3474项分母。
