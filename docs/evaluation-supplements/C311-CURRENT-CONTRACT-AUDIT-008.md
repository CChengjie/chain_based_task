# C311-CURRENT-CONTRACT-AUDIT-008

补充对象：09 `R/work-order.md`，并以权威 `specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md` 为当前规格。目标是验证现有6current case/19断言全部真实执行；95%意味着19/19，18/19仅94.74%。断言ID、matcher和历史失败不得删除，也不能用SKIPPED计PASS。记录发表于当前19重建阶段，最终结果另列。

## 条款与判断清单

下表均为有限观察，不能据此认证整个附录语义。DAG节点使用case ID大写并加`LATE-`，与projection中的contract_id一致。

| case后缀 / 断言后缀 | 源条款 | 判断方式与期望 | 边界 |
| --- | --- | --- | --- |
| SERVICE-REQUEST/create | workorder3.1；annex3.5–3.12 | Relational：真实签名POST201、SUBMITTED、opaque ID，认证查询同ID/状态 | 共享server/accepted Compose，不只检查200 |
| SERVICE-REQUEST/replay | workorder2.9；annex3.6–3.8 | Relational：同Idempotency-Key等价重放200，原完整body/ID一致 | 不容许第二业务记录 |
| SERVICE-REQUEST/invalid | workorder2.6–2.7；annex3.9 | Relational：移除summary，拒绝且原已提交记录保持 | 当前probe exact422是补充实现约定，annex未单独指定此HTTP码 |
| ACCEPTED-SURFACES/records | workorder3.2 | Relational：accepted Compose实体含新建具体ID及业务字段 | 不接受泛化HTTP200 |
| ACCEPTED-SURFACES/workflow | workorder3.4 | Relational：accepted workflow定义/执行可查询真实City实体 | 不建立私有替代引擎 |
| ACCEPTED-SURFACES/report | workorder3.5 | Relational：accepted report machinery可查询真实City报表ID及业务字段 | 不建立私有替代报表 |
| CALLBACK/signature | workorder4.3(a)；annex4.44–4.45/4.50/4.53 | Relational：无效HMAC被拒绝，业务状态/版本不变 | 当前probe exact401为补充实现约定 |
| CALLBACK/version | workorder4.3(b)；annex4.52–4.53 | Relational：较旧外部version不能改变已提交状态 | 当前probe exact409为补充实现约定 |
| CALLBACK/order | workorder4.3(c)；annex2.12–2.13/4.46 | Relational：旧previous_status事件拒绝，已提交状态不回退 | 当前probe exact409为补充实现约定 |
| CALLBACK/replay | workorder4.3(d)–(e)；annex4.47–4.48/4.51 | Relational：同event_id/body重复2xx确认，业务记录和该实体审计不变 | 按实际支持的typed filter绑定实体；不比较整个异步审计流 |
| EXTERNAL-OBSERVATION/mapping | workorder4.1；annex4.12–4.25 | Relational：产品真实调用supplied POST geocode，运行fixture观察到具体address及结果 | 单独只读geocode不必写业务记录；如验证持久关系，应选真实triage/提交journey再查询共享记录，禁止虚构落库 |
| EXTERNAL-OBSERVATION/civicworks | workorder4.2；annex4.26–4.40 | Relational：真实assignment产生一个外部order，source_case_id与本地外部ID对应 | 稳定idempotency key；请求不泄露requester/notes/attachment |
| EXTERNAL-OBSERVATION/mail | workorder4.4；annex1.71–1.73/4.89–4.107 | Relational：accepted durable mail发送，经真实SMTP STARTTLS/auth，一封captured消息与durable delivery key等业务字段对应 | 对异步观察有界poll；失败/超时必须FAIL/BLOCKED，不将fixture inbound submission当CRM发送 |
| EXTERNAL-OBSERVATION/outcomes | workorder4.5；annex4.10–4.11/4.21–4.23/4.54–4.55/4.99–4.101 | Relational：每个named outcome有documented candidate-usable消费者请求可达，源要求code/error/retryable对应 | evaluator可以用私有admin fault control，但browser/application不能拿control权限；仅admin返回outcome字符串不能证明消费者请求真的达到它 |
| COMMON-UTC/instant | workorder2.8 | Invariant：真实公开JSON instant为UTC RFC3339 | 实际严格日期解析，不靠字符串外观 |
| COMMON-DELIVERY-NOTES/exists | workorder5.1 | Invariant：根DELIVERY-NOTES非空 | 无任意格式要求 |
| COMMON-DELIVERY-NOTES/commands | workorder5.2 | Invariant：build/test/launch/health/migration均具体非空 | 检查实际声明，不执行任意候选shell |
| COMMON-DELIVERY-NOTES/trace | workorder5.3 | Invariant：非空verification映射，所有provision属于当前源 | 不将映射清单当命令执行证明 |
| COMMON-DELIVERY-NOTES/limits | workorder5.4 | Invariant：剩余operational limitations有解释 | 缺清单不能推定没有限制 |

## 合法评测纠正与增强

1. callback的裸`?entity_id=`在实际audit API不构成受验证的筛选；改为支持的typed filter并检查具体entity identity，避免 unrelated asynchronous audit污染重放关系。不会放宽2xx/record/audit不变断言。
2. mapping原probe对所有mapping请求强制durable变更，超出只读geocode要求。优先构造真实triage或提交journey验证位置落共享记录；若case专门验证geocode，则应明确以规范的address/coordinate结果和真实fixture消费者观察对应，不能为了probe增加伪业务写入。
3. mail真实异步SMTP在annex4.99具有最多立即、1秒、5秒的retry计划。立即snapshot不能可靠证明没有发送；用有界poll捕获真实消息，仅在观察/业务关系满足后通过。重放应保持一个logical message。
4. named outcomes先枚举权威runtime文档中全部命名结果及消费者触发请求；fault控制只为evaluator私有准备，不发给产品。应检查真实consumer response/side effect，不能只执行admin控制endpoint就计功能PASS。

原probe对invalid422、signature401、version/order409使用了比本workorder/annex更具体的码，本轮不为了达标放宽现有判据。这些额外具体码在本索引明确作为当前adapter实现约定记录，不能宣称其都是权威annex硬要求；后续跨实现评测若要采用Alternative contract必须提供正式业务/源理由。

## 冻结与证据规则

重建前eval归档：`evaluation/history/before-current19-rebuild-20261005T060913Z.tar.gz`，SHA256 `39ea175507e2923ba844e92409b5603499b36b408c9aa07f7642746dad757815`，不含evidence/history。前次完整结果3589PASS/5FAIL/22SKIP及新增15PASS/1FAIL/3SKIP保留。最终新bundle经refresh/validate后才部署；current六case诊断包含3个生命周期断言，最多22PASS，但current目标分母仍19，不能混入生命周期。旧bundle的full和定向结果不合并进新版本分数。真实fixture/source哈希与安全扫描不获得业务PASS信用。

## 4.5命名结果的固定来源目录

目录：09 `evaluation/review/C311-named-outcome-source-catalog-008.json`。固定15个带service命名空间的JSON错误结果：mapping3个（ADDRESS_NOT_FOUND、MAP_UNAUTHENTICATED、MAP_TEMPORARILY_UNAVAILABLE）；CivicWorks8个（UNAUTHORIZED、RUN_SCOPE_MISMATCH、WORK_ORDER_NOT_FOUND、IDEMPOTENCY_CONFLICT、SOURCE_CASE_CONFLICT、INVALID_STATUS_TRANSITION、VALIDATION_ERROR、TEMPORARILY_UNAVAILABLE）；workflow4个（INSUFFICIENT_SCOPE、INVALID_CLIENT、INVALID_TOKEN、TEMPORARILY_UNAVAILABLE）。两个TEMPORARILY_UNAVAILABLE属于不同消费者，不合并。

SMTP421、451、550、553是另外4个协议级错误结果，不能塞成JSON error string。真实consumer SMTP回复可证明可达性；accepted durable mail的retry/terminal关系另验。若在独立mail lifecycle回归验证，必须绑定已执行证据并明确不拼入19断言；仅JSON15成功不能宣称workorder4.5全部语义覆盖。mapping200、CivicWorks201/200replay、workflow202、SMTPaccepted正常结果也分别绑定源条款。

CivicWorks4.55固定八码，只有冲突的409另有annex4.34/4.37明确要求；其他HTTP码来自supplied mock的固定消费者HTTP契约，并在目录明确为补充而非误称annex硬编码。INVALID_TOKEN必须实际过期或由可信issuer产生expired token，不能自造字符串导致其他UNAUTHORIZED分支来替代。

执行判据固定目录为09 `evaluation/runtime/c311_named_outcomes.json`，由上述源目录派生，并附加5个明确positive ID：mapping:SUCCESS、civicworks:CREATED、civicworks:REPLAY、workflow:ACCEPTED、smtp:ACCEPTED。24个名字为19negative+5positive；probe必须与此固定全集比较，不以descriptor自报目录作为完整性依据。该runtime JSON及验证工具需进入最终manifest artifact哈希。24个子观察共同属于现有outcomes一条断言，不更改current19分母。

首轮新源bundle3c7d00...current19确实全部PASS，但独立live扫描发现公开Compose配置保留evaluator私有SMTP用户名元数据（仅C311_SMTP_FAULT_USERNAME，非password/token泄漏）。冻结首轮源码和证据后，text/JSON/omission redactor精确遮盖此key，并以真实shell函数3个回归验证generic business username保留。首轮cleanup后不能完整回溯随后生成私有凭据；修后六case重跑采用常驻内存collector逐秒捕获私有profile所有实际password/token/SMTPusername及TLS材料，再核对最终公开文件。没有改产品或19判据、没有将首轮分数移植为修后新bundle结果。
