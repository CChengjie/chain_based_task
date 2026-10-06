# OPS-REPAIR-FULL-RESULT-20261005：最终达标结果与历史诊断

本文件记录10 OPS当前重建的证据边界，关联 `compressed-chains/10_OPS-CUMULATIVE/R/work-order.md`、`R/contract-dag.yaml` 及 specification-first 的 OPS workorder/operations-delivery-contract 附约。详细边界补充见 OPS-REAL-STORE-RECOVERY-002、OPS-INHERITED-EVALUATOR-003、OPS-OWNED-STORE-OBSERVATION-004。**第九轮同版完整ref为3616/3640＝99.34%，新增OPS24/24＝100%；B旧scope3590/3616＝99.28%，均达到95%目标。ref仍CANDIDATE_FAIL/退出10，保留6FAIL/18SKIP；B旧scope诊断保留8FAIL/18SKIP，新增24NOT_EVALUATED。达标不等于全通过或完整workorder/annex语义认证。历史失败与诊断全部保留。**

## 分母与结果口径

- 当前新增：6个case、24条业务断言，包括seed/migrate 3、backup 6、restore 8、dependency outage 2、UTC 1、delivery notes 4；生命周期3条另列，不计入新增业务24条。
- 当前全量声明断言分母：3640（包含生命周期）；继承旧scope分母：3616。最终需对实际运行声明ID逐项复核，报告PASS、FAIL、ERROR、SKIPPED、NOT_EVALUATED，不能只用适用项分母隐藏未执行项。
- 新增通过率为新增PASS/24；完整声明通过率为全量PASS/3640；旧scope通过率为旧scope PASS/3616。适用断言比例、加权active DAG分数单独报告，不等于完整workorder/annex语义覆盖。
- 诊断选择只能证明所选case，完整运行和B旧scope运行分别保留。不能将多轮诊断拼接成一个正式全量分数，也不能移植09的产品成绩。

## 已实施修复与验证边界

真实产品提供 `backup`、`restore` 运维CLI：备份真实PostgreSQL custom dump、附件文件、恢复关系与完整性清单；恢复进入另一个干净项目，读取真实恢复目标而非源系统。归档格式检查不能代替真实pg_restore和业务内容对比。程序使用实际部署配置与受控时钟连续性，错误恢复不报告ready。产品回归入口为 `verification/test_ops_archive.py` 和 `verification/test_ops_archive_product.py`；具体执行成绩待最终归档核验。

评测继承升级、真实account cookie/CSRF、seed身份读取、源/恢复目标隔离、普通CMP FILE附件准备、见证数据库内容比较、业务状态的明确瞬态归一化和清理所有权边界均有独立索引。评测观察使用实际SQL/普通API，准备失败保留BLOCKED/SKIPPED，错误产品关系保留FAIL。只识别已经过所有权验证的private Compose运行输入；产品公开响应、日志及证据仍检查真实凭据。源及评测配置归档保留，修改夹具本身不能计产品PASS。

## 当前已保存的诊断历史

以下四份已保存summary均为 `DIAGNOSTIC_NOT_FULL_EVIDENCE`，overall score为null。按evidence时间排列；它们与作者侧源码修改轮次分别记录，不据归档文件名推测运行轮次。PASS/FAIL/SKIP列仅统计当前新增24条，不含生命周期。旧证据不删除，历史失败不回填为通过。

| 轮次 / evidence目录 | bundle | 新增PASS | 新增FAIL | 新增SKIP | cleanup | 观察到的问题 |
|---|---|---:|---:|---:|---:|---|
| 1 / `20261005073342-36547-3242527738-candidate` | `3b39daa119ab7130eb458dc601c2c1ac7032db3eb47a3c61aad5334150823588` | 5 | 0 | 19 | 0 | BLOCKED_BY_FIXTURE: BLOCKED_BY_FIXTURE: OPS preparation ordinary OPS preparation failed HTTP 401 /api/v1/service-requests/7b06a310aa7b40558ec0ee16d23e58f6; BLOCKED_BY_FIXTURE: BLOCKED_BY_FIXTURE: OPS preparation ordinary OPS preparation failed HTTP 401 /api/v1/service-requests/d63c5d613b2c78c75fa29d1ce9034e1b; BLOCKED_BY_FIXTURE: BLOCKED_BY_FIXTURE: OPS preparation ordinary OPS preparation failed HTTP 401 /api/v1/service-requests/0ee9f1c067b6e6d3f8a9fdf378202848; BLOCKED_BY_FIXTURE: BLOCKED_BY_FIXTURE: OPS preparation ordinary OPS preparation failed HTTP 401 /api/v1/service-requests/02f1d71fd4665bb8b0d226196dcd0b46 |
| 2 / `20261005074345-45587-255588132-candidate` | `8dc2cf60eefd70ebbbe63706a5f3c8d931f6864ff4ea5a9eb49d2e1b721ebaf0` | 5 | 0 | 19 | 0 | BLOCKED_BY_FIXTURE: BLOCKED_BY_FIXTURE: OPS preparation public seed identity differs from supplied runtime |
| 3 / `20261005075011-54164-1385615073-candidate` | `6b9335381080b8edc63c7229ca4f4a334d80ebece9b06e6529ec397dd2efb2c2` | 13 | 1 | 10 | 0 | BLOCKED_BY_FIXTURE: Probe prerequisite/observation unavailable: URLError; relational comparison failed; BLOCKED_BY_FIXTURE: Probe prerequisite/observation unavailable: RemoteDisconnected |
| 4 / `20261005081103-66540-210292632-candidate` | `25b7c7f757c81588bd8c375cb6f2210a396320abffb3fd7bba45360de6a09f91` | 23 | 1 | 0 | 0 | relational comparison failed |

前三份summary出现401准备失败、seed身份读法不匹配、重启/恢复连接不可用以及附件关系FAIL；最新独立诊断仍保留数据库outage恢复关系FAIL。这些记录分别属于其当时bundle，不能根据后续修改把历史记录解释为已经通过。

## 第五轮来源冻结

冻结清单：`compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-current-fifth-run-source-freeze-20261005.json`。

- 源归档：`evaluation/history/ops-current-before-fifth-run-source-freeze-20261005.tar.gz`。
- 归档SHA256：`455829ca911e25907e3455bb300174af8222f442598ceb9d972300d3b3fd316e`。
- bundle：`25b7c7f757c81588bd8c375cb6f2210a396320abffb3fd7bba45360de6a09f91`。
- runner SHA256：`c1ee57291fc9b0a747eeefa54c28639d6f0b35be848912de71815a8a2ee4c7e8`。
- artifact数量：95；冻结前配置验证PASS。来源冻结本身不产生执行PASS。

第五轮冻结对应的当前独立诊断证据：`evaluation/evidence/20261005081103-66540-210292632-candidate`，审查在该目录的 `run/independent-current-diagnostic-audit.json`。新增23 PASS、1 FAIL、0 SKIP，即23/24=95.83%；生命周期另外3 PASS。总receipt为26 PASS、1 FAIL、3613 NOT_EVALUATED，cleanup=0，overall score=null。包含生命周期的诊断26/27不能替代新增23/24，也不能代表完整3640项。唯一新增FAIL为 `late-10_ops-cumulative-dependency-outage.recovery`，关系比较失败，继续保留。最终全量与B旧scope仍待验证。若版本继续变化应新增版本记录，不能覆盖历史冻结。

## 首轮完整运行历史（非最终验收）

两份证据均绑定bundle `25b7c7f757c81588bd8c375cb6f2210a396320abffb3fd7bba45360de6a09f91`。独立审查已保存为 `evaluation/review/OPS-first-full-independent-audit-20261005.json`。

| 范围 | PASS | FAIL | ERROR | SKIP | NOT_EVALUATED | 分母 / 通过率 | 时长 / cleanup |
|---|---:|---:|---:|---:|---:|---|---|
| ref完整 | 3610 | 5 | 0 | 25 | 0 | 3640 / 99.18% | 3120秒 / 0 |
| ref新增 | 17 | 0 | 0 | 7 | 0 | 24 / 70.83% | 同上 |
| ref旧scope | 3593 | 5 | 0 | 18 | 0 | 3616 / 99.36% | 同上 |
| B旧scope | 3590 | 8 | 0 | 18 | 0 | 3616 / 99.28% | 3085秒 / 0 |

ref证据为 `evaluation/evidence/20261005081458-73490-576929080-candidate`；B证据为 `evaluation/evidence/20261005081458-73491-138317294-candidate`。ref状态为CANDIDATE_FAIL；B使用旧scope显式诊断选择，新增24条为NOT_EVALUATED，overall=null，不能称B完成全3640项。

新增restore在就绪/读取阶段出现RemoteDisconnected，7条恢复断言SKIPPED。旧receipt没有具体请求阶段计数，不能证明首次账户请求已经发送；后续独立真实累计归档复现定位到首次健康检查连接EOF，见下文。此前新增诊断23/24=95.83%仍保留为历史局部证据，不能替代本轮完整运行的17/24。累计99.18%和active DAG分数100也不能掩盖新增回归未达到95%。需继续修复并重新执行完整运行，不拼接局部复跑。

独立审查核验workorder/DAG/附约hash、95项artifact与实际bundle一致，cleanup0，raw sentinel命中0；敏感文件名造成一项历史快照digest被redactor遮蔽的限制也记录在审计。没有认证整个附约语义或所有秘密形式不存在。

## 第七轮完整运行历史（非最终验收）

第七轮完整证据绑定bundle `4b6b3637497048424e4f6af1a9c921ddca06c9452ea47ce90c23219687c916db`。不将后续修复回填为这轮PASS。

| 范围 | PASS | FAIL | ERROR | SKIP | NOT_EVALUATED | 分母 / 通过率 | 时长 / cleanup |
|---|---:|---:|---:|---:|---:|---|---|
| ref完整 | 3608 | 7 | 0 | 25 | 0 | 3640 / 99.12% | 3071秒 / 0 |
| ref新增 | 16 | 1 | 0 | 7 | 0 | 24 / 66.67% | 同上 |
| ref旧scope | 3592 | 6 | 0 | 18 | 0 | 3616 / 99.34% | 同上 |
| B旧scope | 3589 | 9 | 0 | 18 | 0 | 3616 / 99.25% | 3028秒 / 0 |

ref证据为 `evaluation/evidence/20261005092202-91706-142318091-candidate`；B证据为 `evaluation/evidence/20261005092202-91707-352130923-candidate`。ref为CANDIDATE_FAIL，加权active DAG仍为100；B是显式旧scope诊断，新增24条NOT_EVALUATED，overall=null。restore后7条仍SKIPPED，不能根据累计99.12%宣称新增达标。第六轮中断记录保留为INFRA_ERROR，不计完整产品结果。

## 真实累计恢复复现与就绪等待修复

保留的第七轮真实归档SHA256为 `3d4bcedff4d26c1dc0d6f4b1433f831e5cef53ef6bee0eabff251f56a9a4b68f`。使用未修改的交付Go源码重新构建应用，在全新独立PostgreSQL、data与attachments卷上执行真实`restore`，不接入原owner网络，不伪造产品成功，也不替代原身份provider。

真实restore exit=0；首个`/healthz`请求在复现开始后2.124秒出现RemoteDisconnected，约0.212秒后真实健康检查返回200。就绪后，归档原session的账户、附件及FILE记录、audit、workflow、reminders均返回200，且逐项等于原私有profile预期。真实SQL中的127条records及service_requests与快照一致。目标容器Running=true、OOMKilled=false、ExitCode=0、RestartCount=0，独立owned资源cleanup=0。安全复现结果保存在`/tmp/ops-cumulative-real-restore-result.json`，不含profile凭据或业务原文。原Bearer接口依赖已清理的Keycloak provider，本独立复现没有替代其授权；该接口仍须正式评测验证。

该复现证明启动期间的连接EOF可能发生在首次健康检查，不能断言是账户handler panic或业务数据丢失。旧evaluator的restore readiness循环只捕获URLError，而RemoteDisconnected属于ConnectionError，初期EOF会直接中断后续7条断言。修补仅在健康就绪阶段采用20秒单调总预算、单请求最多2秒，捕获URLError、ConnectionError、TimeoutError；持续未就绪仍保留BLOCKED，业务读取EOF不吞掉、不转PASS。12条真实HTTP回归验证短暂EOF后真实就绪、持续503预算截止，以及业务EOF保留失败。Go身份、安全和时钟失败关闭逻辑未改。以上是诊断与评测修复证据，不计正式业务PASS。

## 第八轮current诊断（正确候选与误选历史分别保留）

第八轮冻结为 `evaluation/review/OPS-current-eighth-run-source-freeze-20261005.json`；bundle `bbd887a32596bc27cee830bbb1cb27907ac711573806b4fe2d5dd78d7d9a1971`，artifact数量96。源归档SHA256为 `d7cedead36426ff723030229a387c167a94fc5f853031a5b29b8bb5b21ae858f`。来源冻结本身不产生PASS。

| 实际候选 / evidence | 新增PASS | 新增FAIL | 新增SKIP | 生命周期PASS | 总NOT_EVALUATED | 时长 / cleanup | 用途 |
|---|---:|---:|---:|---:|---:|---|---|
| B / `20261005102755-62698-1220111604-candidate` | 4 | 1 | 19 | 3 | 3613 | 92秒 / 0 | 外部临时launcher误选B，排除ref成绩 |
| ref / `20261005103042-68553-2935728468-candidate` | 23 | 1 | 0 | 3 | 3613 | 106秒 / 0 | 全6个current case诊断，非完整运行 |

误选B原因与修正记录在 `evaluation/review/OPS-eighth-current-wrong-candidate-20261005.json`。修正的是外部临时launcher的候选分支选择，evaluator源码不因此变化；原结果不删除、不解释为ref失败或通过。

正确ref当前新增23/24=95.83%，生命周期另3 PASS；总receipt为26 PASS、1 FAIL、3613 NOT_EVALUATED，status=DIAGNOSTIC_NOT_FULL_EVIDENCE，overall=null。23/24不能写成完整3640项达标，包含生命周期的26/27也不能替代新增分母24。唯一新增FAIL仍为 `late-10_ops-cumulative-dependency-outage.recovery`；恢复关系比较未通过，继续保留，不以异步变化假设解释为已通过。正确候选的restore各项已实际通过，但正式累计运行仍待验证。

## 第八轮正式完整运行历史（新增未达标）

本轮完整ref证据为 `evaluation/evidence/20261005103340-75123-479814275-candidate`，B旧scope证据为 `evaluation/evidence/20261005103340-75124-151023763-candidate`。两者绑定第八冻结bundle `bbd887a32596bc27cee830bbb1cb27907ac711573806b4fe2d5dd78d7d9a1971`。与此前正确current诊断分别保留，不拼接、不重写失败。

| 范围 | PASS | FAIL | ERROR | SKIP | NOT_EVALUATED | 分母 / 通过率 | 时长 / cleanup |
|---|---:|---:|---:|---:|---:|---|---|
| ref完整 | 3607 | 14 | 0 | 19 | 0 | 3640 / 99.09% | 3136秒 / 0 |
| ref新增 | 21 | 3 | 0 | 0 | 0 | 24 / 87.50% | 同上 |
| ref旧scope | 3586 | 11 | 0 | 19 | 0 | 3616 / 99.17% | 同上 |
| B旧scope | 3591 | 7 | 0 | 18 | 0 | 3616 / 99.31% | 3052秒 / 0 |

ref为CANDIDATE_FAIL，active DAG加权分数100不改变新增未达95%的结论。B仍是旧scope显式诊断，新增24条NOT_EVALUATED，overall=null。ref新增三项FAIL全部为seed-migrate的 `.seed`、`.migration`、`.restart`；restore八项和outage两项在这次正式完整运行中均PASS。此前诊断outage FAIL仍保留为旧证据，其原因不能用本轮PASS回填。

### 独立真实待处理事件诊断

seed-before保存有一个真实FILE记录的 `record.created` AUT待处理事件。紧接backup的私有profile另有新增夹具，不能把两者的全部差异归因于seed操作；跨profile只能发现旧事件消失，必须独立复现。使用本轮真实归档SHA256 `44482a0c6dea683198ba288e9bda5972c96fcef39d8452fc7c8da7ee6d08bcdb`，在新隔离PG/app中重建原seed-before完整业务投影，精确核对重建一致后运行正常AUT tick=1。实际消费一个 `record.created` 事件；除单调时钟外，唯一values变化为删除一个 `aut.event.<key>`，其它业务字段及seed身份均不变，关联真实FILE记录已确认。安全结果 `/tmp/ops-cumulative-seed-real-diagnosis.json`，未修改产品，cleanup=0；该诊断没有原provider，不能代替正式运行或证明原三条FAIL的全部操作数。

补充索引 [OPS-QUIESCENT-BASELINE-006](OPS-QUIESCENT-BASELINE-006.md) 将稳定夹具基线映射至workorder3.1–3.4及 `LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE`。后续准备工具应在有限预算内等待真实worker消费已就绪夹具事件并使SQL稳定后捕获基线；不能删除事件、停调度、归一化更多业务字段或消费2099未来恢复队列/提醒。严格后置BUSINESS_SQL比较保留。新helper已在同一真实累计seed-before重建上通过独立验证：9次实际SQL、4.533秒内取得连续3.244秒稳定基线，原1个future queue与2个reminders完整保留，baseline等于第二次真实SQL；安全结果 `/tmp/ops-cumulative-quiescent-helper-real-result.json`。下一轮完整结果仍待来源冻结和独立核验；本诊断不产生业务PASS。

## 第九轮最终正式结果

最终冻结：`evaluation/review/OPS-current-ninth-run-source-freeze-20261005.json`。源归档 `evaluation/history/ops-current-before-ninth-run-source-freeze-20261005.tar.gz`，SHA256 `b793045b898121d7ab0ce3104e801995b2197a8ddc7ce402ba0daf64a9819da9`。bundle `8a0001e15dfd108002adda1c0b3fae22a8dd40c7f46a4ee9455edcc686dd04ba`，runner SHA256 `b4ecacf7646203d4a3c5fa4c78865365701664bc29ca49ce22c4ea0e7f9fd137`，98项artifact。来源身份不代替执行结果。

| 范围 | PASS | FAIL | ERROR | SKIP | NOT_EVALUATED | 分母 / 通过率 | 状态 / 时长 / cleanup |
|---|---:|---:|---:|---:|---:|---|---|
| ref完整 | 3616 | 6 | 0 | 18 | 0 | 3640 / 99.34% | CANDIDATE_FAIL / 3104秒 / 0 |
| ref新增OPS | 24 | 0 | 0 | 0 | 0 | 24 / 100% | 同上 |
| ref旧scope | 3592 | 6 | 0 | 18 | 0 | 3616 / 99.34% | 同上 |
| B旧scope | 3590 | 8 | 0 | 18 | 0 | 3616 / 99.28% | DIAGNOSTIC_NOT_FULL_EVIDENCE / 3059秒 / 0 |

ref完整证据为 `evaluation/evidence/20261005114830-55946-2159519555-candidate`；B旧scope证据为 `evaluation/evidence/20261005114831-55947-232384127-candidate`。两运行退出码均10，按原FAIL状态保留。B新增24条NOT_EVALUATED，overall=null，不能称B运行了完整3640条。ref active DAG加权分数100、适用断言分数99.83%另列；这些口径不能替代包含SKIP的完整99.34%。未合并任何历史局部重跑。

实际seed/migration/restart控制均exit0、health与普通业务读取200，严格BUSINESS_SQL前后完全一致、变化数0。准备使用正常worker的稳定基线：seed操作基线7次SQL、3.644秒/稳定3.339秒；backup操作基线7次、3.5秒/稳定3.217秒，archive基线7次、3.403秒/稳定3.133秒；pending事件0，观察器未修改状态，credit=false。恢复8条与outage2条均PASS，20秒健康等待内的真实暂时ConnectionResetError仍留安全阶段证据；业务断言条件未放宽。

### 残余FAIL与SKIP

ref的6项FAIL分别为 `base.active-services`、`prod.notes.valid-provisions`、`cov90.aut.notes.source-locator-validity.604` 三项静态检查，DATA unsupported export的 `.status.217`、`.error.218` 两项状态/JSON检查，以及 `late.web.branding-organisation-name` JSON检查。静态来源兼容、累计合同supersession及品牌表示需要各自审查；这份结果不能把它们统一归因为累计实现缺失、超时或数据丢失。FAIL继续保留，不转SKIP或PASS。

18项SKIP为RPT10项与WEB8项。RPT包括source_channel审计过滤、status_transition/assignment/collaborator_change/workflow_execution/identity_link/password_reset/origin_class_override七个审计家族、contact export和retention；WEB包括六个真实客户端观察矩阵、alternate server configuration和deleted route。原因是这些具体观察夹具未绑定；全部仍计入严格通过率分母，没有统一归为deferred。B另外保留8项FAIL，具体ID与原原因见B清单，不复用前轮清单。

逐项清单：[ref未通过ID](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-ref-nonpass-ids-20261005.json)、[B未通过ID](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-B-nonpass-ids-20261005.json)。本轮安全残余元数据见 `evaluation/review/OPS-final-ref-safe-residual-metadata-20261005.json`。

### 独立审查与继承绑定

[ref独立审计](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-ref-independent-audit-20261005.json)、[B独立审计](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-B-independent-audit-20261005.json) 和 [root复核](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-root-independent-audit-20261005.json) 核验3640个唯一声明ID、各scope分母和回执算术、bundle、98项artifact、workorder/DAG/annex与外部mock来源hash，均与冻结一致。96个安全观察artifact校验SHA一致，raw sentinel命中0；私有运行扫描ref52种、B40种实际凭据，raw凭据及TLS原文命中均0。私有profile和备份归档没有复制进公开evidence。静态模式及已捕获值扫描不能证明所有可能秘密形式均不存在；敏感文件名导致历史快照的一个digest被redactor遮蔽的限制仍保留，通过原artifact与完整bundle另行核验。

最终lineage为v23，v22保存至 `compressed-chains/lineage/history/ref-b-lineage-v22-before-ops-rebuild.json`。按sorted relative_path的既有算法核对20棵源码树、9组继承pair，全部pair逐字一致；仅10ref更新，前19树pin保持。10ref SHA256为 `5a7d959f975cba8eefce6dafd88843bfffb122a90b44149dd1f1b27f56f9598f`，09ref与10B同为 `c2f0318d2273e79bc6b5411d7f0b1359d8a406c601a5cc39caac30de7afd278e`。持久审计见 [继承核查](../../compressed-chains/10_OPS-CUMULATIVE/evaluation/review/OPS-final-lineage-audit-20261005.json)。

真实累积恢复、待处理FILE事件与quiescent helper诊断已保存至 `evaluation/review/OPS-cumulative-real-restore-audit-20261005.json`、`OPS-cumulative-seed-diagnosis-20261005.json`、`OPS-cumulative-quiescent-helper-audit-20261005.json`。这些诊断支持修复解释，不额外计分。全部24条当前声明断言已通过，完整workorder/annex语义覆盖、跨主机恢复和未绑定观察仍不由此自动认证。
