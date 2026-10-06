# FED-INHERITED-REPAIR-001：06 累计旧功能与评测前置修复

本记录补充实现和评测连接方式，不放宽 work order 或判断条件。外部来源说明见 `FED-EXTERNAL-FIXTURE-001.md`。

## 旧证据的准确含义

`.release-20261003125734-4036-638827290/20261003125734-4036-742611951-B/assertions.jsonl` 是被中断的 **B** 运行，不是当前 ref-answer 的完整结果。重新统计为 1295 PASS、663 FAIL、1164 SKIPPED。失败分类机器清单见 `docs/evaluation-results/ref-chain/fed-failure-triage.json`。不能据此声称当前 ref 有 663 个产品失败。

267 个 `cov90-data-csrf`、254 个 `cov90-cmp-csrf` 后继阻塞需要从候选系统真实会话取得 CSRF；144 个管理员先决条件阻塞需要候选真实登录；AUT execution ID 缺失需要真实触发和执行。这些不是外部 Mock 能替代的产品结果。

## 文件、需求与 case 对应

| work order / DAG 范围 | 修复与判断方式 | 对应 case / 回归 |
|---|---|---|
| 02 SYS：会话与生命周期（8.6–8.10、9.1–9.14），03 DATA / 04 CMP 继承会话 | 会话投影提供 session-bound CSRF；FED 使用继承的随机会话及 idle / absolute 限制。关系判断：登录、读取会话、过期、退出后不可再使用 | `cov90-data-session-fixture`、`cov90-cmp-session-fixture`；`fed_session_test.go` |
| 04 CMP：联系人类别目录，原 `cmp.categories.*` 对应 DAG 节点保持原绑定 | 新增 `control-cmp-category-catalog-auth`，真实登录后携带 session 读取管理目录；保留原四项 Exact / Invariant 断言，未经认证不要求管理接口返回 200 | `cmp-contact-category-catalog` |
| 05 AUT：工作流定义、版本与并发更新 | PATCH 保留省略字段，替换允许字段；陈旧 If-Match 拒绝且状态不变；激活选择当前定义版本，草稿更新不替换 active_version | `aut-admin-workflow-lifecycle`；`aut_versioning_test.go` |
| 05 AUT：表达式、条件与 dry run（含 14.5） | 真实条件真值、受限表达式与输入校验；dry run 不产生动作或 execution 记录 | `aut_conditions_test.go`、AUT 表达式单元与 HTTP 回归；沿用现有 AUT case 定义 |
| 02 SYS：City SMTP / identity 外部观察，03 DATA：OAuth 服务客户端 | 单轮隔离 Mailpit / Keycloak，与候选同网；adapter 绑定真实外部观察。Keycloak 签发有效和缺 scope token，introspection 鉴证；临近过期重新签发 | SYS `python_case`；`cov90-data-export-*` / `cov90-data-oauth-missing_scope` |
| 所有累计契约的执行基础设施 | 保留单一 `evaluation/run.sh`；CLI 超时删除本轮独立容器，日志与清理设置上限；超时仍为基础设施失败 | runner 配置、语法验证；City 独立启停与令牌 smoke |

## 实际验证与限度

2026-10-03 定向运行：`evaluation/evidence/20261003153128-24451-1330513751-candidate/summary.json`。7 个选中 case，48/48 inherited 检查通过；加上生命周期及 setup controls 共 55/55 applicable assertions PASS，cleanup_status 为 0。这是诊断子集，未执行的 case 保留 NOT_EVALUATED，不能替代全量分数。

2026-10-04 后续补丁已实现 AUT scheduler、CMP source outbox、真实动作和持久执行记录；全量验收结果尚待新版评测。固定 opaque Mock token 仍不能代替签名身份断言。真实 expired、wrong audience、unknown client fixture 已接入；wrong issuer、invalid signature 等边界仍需独立验证，不把缺失项计为通过。


## 后续旧功能补齐（2026-10-04）

- SYS 指定 City directory 的 6 个 staff 与 2 个 constituent：首次初始化哈希密码、稳定 opaque ID、实际 roles/department/district/language/profile；重启不覆盖已修改账号。来源 `specification-first/episodes/C311-REF-SYS/annexes/city-directory.json` 与 SYS work order 的种子账号/持久性条款；对应 `cov90-sys-seed-*` 和相关 role 前置 DAG。
- DATA 管理员接口使用应用 role；staff 身份可被授予/撤销管理员权限。对应 `cov90-data-models-schema`、client/import/sink 管理节点。`data_role_authorization_test.go` 明确验证匿名 401、未授权 403、授予后 200、撤销后 403。
- DATA 6.7–6.28、7.1–7.14：新增 staff audit-events 列表，补 integration clients、imports、sink messages 的分页、typed filters、排序及 session/query-bound snapshot token；对应 `cov90-data-list-0-*` 至 `cov90-data-list-3-*`。审计读取不制造事件。event-log 和完整审计归属仍不宣称已完成。
- CMP 字段校验：DATE/DATETIME/EMAIL/URL 格式、数字范围、多值数量、USER/RECORD reference 和锁内 unique 校验；错误返回前不提交，保留 AUT source-event hook。对应 `cov90-cmp-validation-*`。
- AUT 真实执行细则及限制见 `FED-AUT-IMPLEMENTATION-001.md`，条件投影修复见 `FED-AUT-CONDITION-PROJECTION-001.md`；不把合法额外 `reason` 字段误判为失败，仍验证 position/holds/数量/顺序/类型。
- FND 公开帮助复用继承实现，恢复 EN/ES/VI 语言、内容与 UTC 时间；不再用只含时间的 exact-path handler 遮盖继承接口。
- 启动变体改为明确向容器注入 case environment，包括空值和 0；修复前 host environment 对 resolved Compose JSON 不生效，不能用旧结果证明产品未拒绝非法输入。

## 修复前完整候选证据

`evaluation/evidence/20261003153421-36397-700117924-candidate/` 全部 case 已执行，原始 receipts 为 1728 PASS、1039 FAIL、626 SKIPPED。报告状态为 CONFIG_ERROR，正式 score 为 null：10 条负向 OAuth SKIPPED 因原因前缀大小写被汇总器误判为“断言未产出”。原始证据保留，不能将 receipts 的比例当作正式 score。汇总器修复依据结构化 `precondition_blocked` 分类，兼容历史前缀；真正缺失仍为配置错误，SKIPPED 仍为阻塞。

产品完整 Go 测试与 AUT/CMP/角色回归 race 测试已通过。配置验证通过；定向实际评测与新版全量分数待记录。


## 合并后的第一轮诊断

`evaluation/evidence/20261003162218-85734-1717029893-candidate/summary.json`：63 个选中 case，282 PASS、34 FAIL、0 SKIPPED；3077 个未选中的断言为 NOT_EVALUATED。inherited 为 277/311，cleanup_status=0，状态 DIAGNOSTIC_NOT_FULL_EVIDENCE，正式 score=null。已覆盖真实 8 个目录账号、DATA schema/list0/负向OAuth、CMP校验及AUT真实执行前置。剩余失败继续处理，不以该子集充当全量成绩。


对应补充索引：`FED-EXTERNAL-FIXTURE-001`（外部来源）、`FED-OAUTH-NEGATIVE-FIXTURES-001`（真实负向签发）、`FED-AUT-CONDITION-PROJECTION-001`（合法结果投影）、`FED-AGGREGATION-BLOCKED-001`（阻塞汇总）、`FED-FAILED-RERUN-001`（诊断选择/等待）、`FED-AUT-IMPLEMENTATION-001`（真实执行与限制）。每份文档分别给出 workorder 来源与 case/DAG 关联。


后续边界修复：DATA audit snapshot 绑定实际 role/department/district membership，membership 改变后旧 continuation 不再可用；缺 scope metadata 时仅允许 own 事件，不放大部门权限。CMP namespace 完整返回 application_ids 与时间元数据。`cov90-cmp-custom-fixture` 原 text="custom" 长度 6 超过业务 fixture 的 max_length=5；只改成合法 text="valid"，保留 cov90_custom="historical" 及所有目标断言，避免正确验证器被误报。AUT 执行列表的 workflow_id 过滤修复继续通过真实产品请求检验。


第二轮同组诊断：`evaluation/evidence/20261003163429-29170-183052737-candidate/summary.json`，308/316 PASS（97.47%），8 FAIL、0 SKIPPED；inherited 303/311，cleanup_status=0。剩余 startup 两条因连续读取快照来源被清空；HTTP_CALL 六条因 OAuth token 请求缺 workorder 12.3 的 workflow.execute scope。两者继续修复，原证据不追溯改写。此 97.47% 不代表全量 evaluation。

第三轮同组 ref 诊断：`evaluation/evidence/20261003164339-67192-2743114458-candidate/summary.json`，63 个 case，316/316 PASS、0 FAIL、0 SKIPPED；inherited 311/311，cleanup_status=0。

继承修复以 35 个明确文件回补到 05 AUT ref，排除 FED 代码、FED 会话与持久状态改动，并保留 05 原部署、annex、reference slice。随后同步 `06/B = 05/ref`。B 同组诊断为 `evaluation/evidence/20261003165310-50627-718531194-candidate/summary.json`，316/316 PASS、inherited 311/311、cleanup_status=0。此处 runner role 为 candidate、candidate 路径为 B，选中 case 均为共同 inherited 范围，不冒充全量 B/ref release。两个 100% 均仅是诊断子集。

全量 ref 运行 `evaluation/evidence/20261003164338-66933-55469752-candidate/` 发现：缺少 CSRF 的请求实际撤销 integration client，导致后续 valid bearer 请求 INVALID_CLIENT。这是产品写入保护缺口及后继状态污染，不能把 token 改成其他客户端来绕开。正常 fixture 必须取产品真实 session CSRF，显式负向请求不能自动补 token。

## 418 FAIL / 1790 SKIPPED 后续修复（2026-10-04）

修复基线为 `06/evaluation/evidence/20261003180518-41266-214634405-candidate/`：1185 PASS、418 FAIL、1790 SKIPPED，共3393断言。保留原证据，不追溯改分。

- 核心阻塞是产品将含 NUL 的事件 fingerprint key 写入 PostgreSQL JSONB，提交失败后回滚会话，但登录仍报告成功。改用无冲突 JSON 二元组键，兼容旧文件快照；保存失败返回503且不发成功cookie。真实 PostgreSQL 回归验证注册、登录、后继cookie会话/CSRF、profile与数据库恢复。见 `FED-DATA-JSONB-SESSION-001`。
- 正常 AUT 夹具请求改为复用真实登录cookie jar；显式CSRF/Origin负向请求保持负向条件。DATA/CMP登录capture使用runner支持的step级capture。夹具控制不计覆盖，不将缺session变成PASS。
- DATA补准确Origin CORS、鉴权前correlation、API文档；真实PG CLI导入/导出验证session、ID、事件保留。CMP补当前角色过滤的applications与enabled namespace关联。CLI成功导入当前仍要求维护窗口/重启。见 `FED-DATA-CMP-GATEWAY-CLI-002`。
- AUT新增有界启动时钟高水位检查，以及token endpoint连接失败与target共用的两次重试预算。两节点AUT race回归通过。见 `FED-AUT-CLOCK-HTTP-002`。
- Keycloak真实外部负向fixture补wrong issuer和invalid signature。隔离provider smoke同时验证六种token来源，文件权限0600，不使用未签名token替代。
- 报告阶段保留sentinel scanner v2的路径分类证据，追加report命中数，不再覆盖为旧版hash-only摘要；敏感内容检测与硬失败规则保留。

当前全量重跑为 `20261004051816-18400-60233279-candidate`；运行期间产品与评测定义冻结。最终分数尚未产出，不能以单元测试/夹具smoke声称95%或修复全部问题。

该轮随后因合法空时钟variant与恢复时钟冲突中断，退出143，无正式分数；`interruption.json`记录原因，原始断言保留，本轮自有资源已清理。根因及修复见`FED-AUT-CLOCK-MODE-FIXTURE-003`，未放松产品回退拒绝。

恢复诊断`20261004053332-36605-23744952-candidate`：8个选中case，45 PASS、0 FAIL、0 SKIPPED，3348 NOT_EVALUATED，cleanup_status=0。验证合法空时钟后的登录/CSRF、DATA模型、CMP完整目录和2000年回退拒绝；正式score=null，不能替代完整成绩。

SYS后续身份配置与token边界见`FED-SYS-IDENTITY-ADMIN-002`；CMP目录与文档累计替代见`FED-CMP-CATALOGUE-SUPERSESSION-003`；累计词汇表精确并集见`FED-CUMULATIVE-VOCABULARY-002`。05/06产品全Go验证通过。

已同步`06/B = 05/ref-answer`与`07/B = 06/ref-answer`，01–10全部successor B文件树一致性校验通过；lineage manifest新增明确hash方法，旧manifest保存在lineage/history。不将字节继承核验误称为B行为通过。

随后两轮`20261004054119-49303-1324514818-candidate`（ref）和`20261004054304-70510-2667316007-candidate`（B诊断）仍受跨进程时钟故障影响而中断。两轮均143退出，summary正式score/assertion_score=null、execution_scope=interrupted、full_evidence=false、release_eligible=false、cleanup_status=0，本轮容器完整清理。原因是本机系统Python3.9的time.monotonic起点在各解释器内不同，不能跨进程作差；共享CLOCK_MONOTONIC修复、20项回归及真实旧进程停止晚写边界见`FED-AUT-CROSS-PROCESS-CLOCK-005`。

普通评测中断转发及有界清理见`FED-EVALUATOR-SIGNAL-CLEANUP-004`；两个实际中断已验证清理成功并落下明确未完成证据。CMP评论按真实parent read权限处理、撤权即时生效见`FED-CMP-COMMENTS-READ-004`。

### 完整执行与下一批修复（2026-10-04）

ref 完整执行 `20261004060417-20575-2936611462-candidate`：3393 项断言，3169 PASS、173 FAIL、1 ERROR、50 SKIPPED，cleanup_status=0。全体声明断言的 PASS 占比为93.40%；报告 assertion_score=94.80 排除了 SKIPPED。由于正向监听地址变体未推进恢复后的业务时钟，运行状态为 INFRA_ERROR，正式 score=null，不据此声称达到95%或通过发布校准。

B 的全部继承范围诊断 `20261004060804-98091-1278210174-candidate`：821 个选中 case（818 个继承 case、3 个控制 case），3164 PASS、172 FAIL、1 ERROR、29 SKIPPED、27 NOT_EVALUATED，cleanup_status=0。正式 score=null，当前节点增量不在此诊断范围。

随后合入 SYS 角色鉴权、审计过滤和账户审计、语言及重置链接、日志路径去敏；DATA 首次提交时间与类别验证；CMP 记录列表、页面、图表、附件和字段兼容性；AUT 静态条件、动作赋值类型和错误码。05/06 产品集成副本的完整 Go 测试均通过。每项细则及来源条款分别记录于对应的唯一编号补充文档，未以测试修改代替产品缺口。

评测器补充显式 null/false 引用、高精度 RFC3339、正向启动变体时钟推进、独立会话夹具和实际部署时钟关系。重复资源允许有业务依据的409或422，但新增创建前后读取与整资源不变关系断言。新增断言已登记到原 DAG 投影。21 个 late FED 跳过项属于未绑定隔离夹具；仅对审计保密准备真实登录和非空审计绑定，其余缺少的身份回调、会话时间、浏览器、产品数据及验证索引继续保留明确阻塞，不生成预录通过结果。

再次同步06/B与05/ref、07/B与06/ref，并通过01–10 successor 文件树核验；v10 lineage 保存了旧哈希快照。对上述完整执行中的失败与跳过选择180个 case（157个目标、23个前置依赖），无未解析 capture；运行 `20261004065837-35088-1495032659-candidate` 进行修复诊断。其结果只用于定位，最终通过率仍需当前版本的完整执行。


### 后续定向验证与全量复核

180-case 诊断 `20261004065837-35088-1495032659-candidate`：476 PASS、79 FAIL、20 SKIPPED、2825 NOT_EVALUATED（3400项），cleanup_status=0。随后104-case 诊断 `20261004072534-21488-1013817913-candidate`：244 PASS、17 FAIL、20 SKIPPED、3120 NOT_EVALUATED（3401项），耗时204秒，cleanup_status=0。其中DATA所选30项、AUT所选92项全部通过；剩余SYS身份协议实现及公共会话夹具、CMP版本和删除关系继续修复。

最终六类修复及必要前置的12-case 诊断 `20261004073609-68843-170921048-candidate`：39 PASS、0 FAIL、0 SKIPPED、3364 NOT_EVALUATED（3403项），耗时110秒，cleanup_status=0。实测密码重置重放、HTTPS正确Origin、非法版本无写入与DELETE后资源不存在。子集通过不作为全量分数。

当前完整ref复核为 `20261004073945-78700-297717565-candidate`；全部继承范围B复核为 `20261004073946-78828-1215911215-candidate`。运行期间产品和evaluation冻结。早期证据发现SYS发布版本关系与CMP列表旧断言仍有失败，正在仅于临时副本准备修复；最终统计须等summary落盘，不以运行中计数代替最终报告。当前版本声明3400条case断言及3条生命周期控制，共3403；相对于3393项基线新增10项，不隐藏分母变化。


完整复核 `20261004073945-78700-297717565-candidate`：3337 PASS、46 FAIL、20 SKIPPED，共3403项，全量PASS比例98.06%；排除跳过后的适用断言分98.64%。状态CANDIDATE_FAIL、cleanup_status=0，耗时1700秒。正式DAG score=100仅代表49个active节点/113权重，不能代表720 partial、568 deferred的完整语义通过，也不代表当前FED组已认证（该组active数仍为0）。

同版本B全部继承范围 `20261004073946-78828-1215911215-candidate`：3329 PASS、47 FAIL、27 NOT_EVALUATED；其中继承断言3321 PASS、47 FAIL，通过率98.60%。诊断正式score=null，cleanup_status=0、1704秒。旧功能尚有失败，不宣称B全部通过。

对比原418 FAIL /1790 SKIPPED，ref减少372 FAIL与1770 SKIPPED。独立统计验证全部声明断言存在、无重复、证据摘要与算术一致。分母由3393增至3403，跳过仍计入全量通过比例的分母。

上述完整快照结束后合入014–022及late身份隔离补丁：SYS/CMP发布与版本夹具、真实身份服务停机、OIDC/SAML真签名、拒绝裸JSON身份、实际provider密码、重启readiness、真实CMP范围与附件绑定、AUT相对未来调度以及请求因果审计。两个产品合并后完整Go测试和评测配置验证均通过；选择ref/B全部失败与跳过及必要前置，共51个case进入新诊断，未发现未解析capture。修改后版本的完整分数待重跑，不沿用历史98.06%。


### v14 定向验证与完整复核（进行中）

修补024–026并绑定真实CMP夹具后，51-case诊断 `20261004083049-20545-1308122445-candidate` 实测241 PASS、0 FAIL、15 SKIPPED、3147 NOT_EVALUATED，cleanup_status=0。历史所选失败均通过，另5个跳过项取得真实证据；这仍是子集诊断，不是完整评分。

v14完整ref为 `20261004083552-49413-2352732643-candidate`；B全部继承范围诊断为 `20261004083552-49412-893126859-candidate`。两轮运行期间正式产品和evaluator冻结，补丁仅在临时目录准备。完整运行发现固定seed英文正文与当前合法发布版本冲突，以及累计夹具使DATA账户读取跨页；最终状态与统计须以两轮summary及独立核算为准。


v14 最终完整 ref：3379 PASS /8 FAIL /1 ERROR /15 SKIPPED，3403项，全量PASS99.29%，适用断言诊断99.73%；INFRA_ERROR，正式score=null，cleanup0，1799秒。B继承范围：3366 PASS /2 FAIL，99.94%；全报告3374 PASS /2 FAIL /27 NOT_EVALUATED，formal null、cleanup0，1767秒。独立核查声明ID完整无重复、摘要及算术一致。剩余8FAIL是两条当前英文发布比较及六条账户导入/类别全分页读取，ERROR是真数据库停机健康检查15秒超时。

两轮结束后合入027–034真实产品与测试修复，当前成绩仍属于v14冻结快照，新版本必须重新完整执行。029证明原session/账户与CMP文件保留的真实容器观察切片；031证明真实浏览器保存/刷新/服务器读取；不因此将对应DAG partial自动提升为完整认证。


### v15 定向修复实测及完整复核

`20261004091154-59266-2826029339-candidate`：25个case定向诊断，52 PASS /0 FAIL /0 ERROR /12 SKIPPED /3339 NOT_EVALUATED，cleanup_status=0，110秒。索引027–034覆盖provider同subject资料更新、实际record下载artifact、真实Docker保留重启、当前英文发布比较、真实浏览器save/reload及独立server read、有界全分页、custom-field因果审计、数据库健康deadline。原case声明3403断言不减量，跳过仍不计通过。

剩余12跳过为真实FED claims projection、8种invalid及3种session边界，正在临时副本调查；缺失夹具与协议不从旧SYS成功登录推算通过。05/06完整Go测试均PASS；两个包validate-only PASS；全9个后继B文件树一致。lineage v15，v14原始05/06产品树由旧06/07B归档保留，历史manifest另存。

v15开始完整ref和全部继承范围B复核，正式代码冻结，不以52个定向PASS替代全量成绩。浏览器真实依赖以运行时环境参数传入，不进入产品配置；未安装依赖时保持明确阻塞。


v15 最终完整ref `20261004091524-70212-855928553-candidate`：3390 PASS /1 FAIL /12 SKIPPED，3403项，全量PASS99.62%，适用断言99.97%；状态CANDIDATE_FAIL，正式DAG score100（仍仅49 active /113权重），cleanup0，1907秒。剩余FAIL是SYS真实数据库停机时健康检查等待状态锁，034追加同一deadline覆盖取锁与数据库探测；不得将本轮100的active DAG分称整体通过。

同版本B继承诊断 `20261004091524-70211-257654455-candidate`：旧功能3368 PASS /0 FAIL，100%；全报告3376 PASS /27 NOT_EVALUATED，formal null、cleanup0，1874秒。B已通过本轮全部旧功能case，不等于执行当前FED增量。

解冻后合入035–039：真实独立部署的联邦session时钟与30分钟/8小时HTTP边界、真正Code/PKCE多跳与claims/state/nonce、provider签名backchannel logout、实际Keycloak mapper负例、标准OIDC单目标signature/issuer/expiry故障。12个此前未绑定case现在具有实际执行能力，准备阶段不算通过，最后仍须本版本run.sh现场执行。追加启动readiness中断和预算清理边界，避免新夹具吞中断或留下资源；完整响应证明只白名单脱敏持久化。

## v16 最后13项实测与完整复验

最后一组诊断 `20261004101601-89886-150883704-candidate` 为11 PASS /5 FAIL /3387 NOT_EVALUATED、0 SKIPPED、cleanup0：数据库故障和7项联邦检查通过；三项mapper因产品origin传参缺失、两项会话因Python3.9不支持纳秒时间而失败。没有用准备成功代替实际行为，修复记录为041。

修复后同13case诊断 `20261004102154-98805-752724043-candidate`：16 PASS /0 FAIL /0 SKIPPED /3387 NOT_EVALUATED，216秒、cleanup0。其中包括13case与3生命周期control，正式score仍null。这一轮所有12个先前跳过的case均真实执行通过。

lineage v16 保存v15原始B树，05ref=06B、06ref=07B，全部9个相邻关系实核通过；所有新增执行helper纳入指纹。冻结后已启动完整ref与B全部继承case复验，结果未结束时不报最终分数。

独立证据复核发现037 callback配置恢复的attributes摘要不同，driver仅记录restored=false却未阻断case；该缺口另记042。已主动中断两轮刚启动的完整评测（20261004102616-6073-479724690 ref、6072-247284640 B）：79秒、退出143、INFRA_ERROR、score null、cleanup0，附interruption.json。037的会话撤销行为通过不能被解释为provider配置完整恢复。先修复真实恢复与无条件检查，再重新冻结测量。

最终收尾042–044：provider属性按真实Keycloak merge语义完整恢复，无条件GET摘要不符即FAIL；安全签名证明只改字段名保留摘要/布尔，不放松秘密去敏；035自有独立部署清理85秒总预算、真实标签与网络残留检查，失败不能PASS。044真实HTTP200/401、清理1.318秒、全部自有资源清空；回归及唯一边界索引已保存。上次中断的042诊断自动cleanup=1，已只对精确自有project人工清理，manual-owned-cleanup.json保留原失败状态，未改写为自动成功。

最终冻结诊断 `20261004104121-47854-615631005-candidate`：16PASS/0FAIL/0SKIPPED/3387NOT_EVALUATED，cleanup0；独立安全审计20份artifact摘要准确，三份mapper JWT证明、三份fault证明数组与未发凭据False保留；provider配置恢复true；两套session夹具实际资源残留0。77项执行/回归artifact全纳入bundle指纹；snapshot对test_session_owned_cleanup.py的单项hash被现有敏感key规则脱敏，独立审计明确记录此限制，并重算包含原manifest全部artifact摘要的完整case bundle与run version匹配，未将脱敏值直接当作hash匹配。

新完整ref `20261004104547-19811-1767523750-candidate` 与B全继承 `20261004104121-47855-379718570-candidate` 执行期间冻结代码，最终统计待完成。

v16 完整ref最终实测3403PASS/0FAIL/0ERROR/0SKIPPED，1961秒，cleanup0；B全旧scope为3367PASS/1ERROR（健康指标锁），1798秒，cleanup0。独立核算保存在FED-FULL-SNAPSHOT-V16-RESULT.json，完整ref100%不掩盖B已真实复现的潜在缺陷。045将metrics计数与业务状态锁分离；05/06完整Go suite通过，真实middleware持锁HTTP与race回归通过。按v17同步06B/07B，v16原始树归档，当前开始真实停机/恢复定向与新版本全量确认。

## v17 最终完整结果

ref `20261004112502-69697-200533316-candidate`：3403PASS/0FAIL/0ERROR/0SKIPPED，1979秒，status PASS，cleanup0。B `20261004112502-69696-1266924130-candidate`：3376PASS/27NOT_EVALUATED，其中旧功能3368/3368 PASS，1744秒，cleanup0。正式B score null（旧范围诊断）；没有将FED新增未评测项算PASS。两轮数据库停止和恢复均通过，metrics中间件锁超时已验证修复。

独立核算3403唯一声明、无重复、记录摘要和分母准确，bundle/77项原manifest哈希及lineage v17文件树一致，所有9相邻关系通过。结果见 `FED-FINAL-REPAIR-RESULT-V17.md`、`FED-FULL-SNAPSHOT-V17-RESULT.json`、`FED-FULL-SNAPSHOT-V17-CONFIG-AUDIT.json`。100%只认证当前可执行断言；720partial/568deferred不因此升级或视作完整语义认证。当前未commit。
