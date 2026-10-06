# C311-REPAIR-FULL-RESULT-20261005

最终修复后的**本轮新增19项断言全部通过：19/19=100%**，0FAIL、0SKIPPED。另3项生命周期检查通过。这个新版本只执行了全部6个current case，因此正式overall score为`null`，不能称整个workorder或权威附录完整覆盖，也不能把先前版本累计99.25%移植为新版本全量分数。

| 最终新版本范围 | PASS | FAIL | SKIPPED | NOT_EVALUATED | 分母 | 通过率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 本轮新增current断言 | 19 | 0 | 0 | 0 | 19 | 100% |
| 生命周期（独立列出） | 3 | 0 | 0 | 0 | 3 | 100% |
| 完整声明回执 | 22 | 0 | 0 | 3594 | 3616 | 未执行新版本全量，不给overall分数 |

最终证据：`compressed-chains/09_C311-CUMULATIVE/evaluation/evidence/20261005065524-89519-50494725-candidate`，149秒，cleanup0。最终bundle `434a6a37ad16f9583c39c2f2e66964396b1ce6c6732ec9ceeba3e90e0b3ae374`。独立审计为该目录`independent-current19-final-audit.json`，对应review副本`C311-current19-final-audit-20261005.json`。下面的全量99.25%和B99.30%是较早2db11版本的历史结果，保持原始失败/跳过不变。


## 最新新增范围修复

本轮保留原6个case及19条断言，修正callback审计的实体过滤并拒绝错误/空响应产生假通过；mapping通过真实查询、显式确认创建和持久记录验证；mail通过真实认证SMTP、Mailpit实际捕获及投递键与持久队列关联验证。24个named outcomes均执行真实HTTP或SMTP消费者操作，过期token自然等待失效。外部等待设置硬时限，缺失观察保留失败。边界与夹具规则记录于补充索引008、009。

原生产品测试、外部mock测试、8项probe回归与配置验证均通过。09ref已同步10B，当前lineage v22；全部9对邻接目录一致。当前09ref/10B树哈希为`c2f0318d2273e79bc6b5411d7f0b1359d8a406c601a5cc39caac30de7afd278e`。完整workorder/附录语义覆盖仍未独立认证。

## 历史全量结果（2db11版本，以下描述均为当时状态）

冻结正式完整ref的严格通过率为 **99.25%（3589/3616）**，达到累计95%目标。09新增单独为 **78.95%（15/19）**，当时尚未达到95%；权威附录完整语义覆盖未被独立认证。完整声明3616项、09新增19项；旧scope含控制与生命周期3597项。SKIPPED和NOT_EVALUATED不计PASS。active-DAG加权分数与适用断言分数另列，不能替代完整分母。

| 范围 | PASS | FAIL | SKIPPED | NOT_EVALUATED | 分母 | 含跳过项通过率 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ref全量 | 3589 | 5 | 22 | 0 | 3616 | 99.25% |
| ref新增C311 | 15 | 1 | 3 | 0 | 19 | 78.95% |
| B旧scope含控制和生命周期 | 3572 | 7 | 18 | 19（当前项，不属旧分母） | 3597 | 99.30% |

## 修复与证据

分别记录原生Go/浏览器回归与正式产品评测，前者不拼入正式分数。新增领域通过accepted Compose记录、原automation/RPT machinery、真实owned Keycloak、外部mapping/CivicWorks消费者服务取得观察；私有descriptor/identity/控制权限不复制入公开证据。

补充索引：C311-OPS-EVAL-001；C311-EVALUATOR-INHERITANCE-002；C311-BROWSER-DOMAIN-003；C311-EXTERNAL-FIXTURES-004；C311-ACCEPTED-REPORT-EXPORT-005；C311-CLIENT-GRANTS-006；C311-DELIVERY-CONFIG-007。各索引绑定实际源条款、DAG节点、case/assertion或原生回归范围。

007保留原断言及45继承输入，按源必需追加MAP_BASE_URL/MAP_API_TOKEN/CIVICWORKS_CALLBACK_BASE_URL，exact48。未更新的B旧45声明出现FAIL时，应单列为当前配置扩展覆盖继承断言；不改B或排除断言，真实完整分数保留FAIL。

## 剩余验证范围

六current诊断只证明19项中的具体有限场景。权威annex存在，但inventory仍not_independently_certified，不能声称完整语义闭包。mapping查询与durable effect耦合、SMTP异步观测、完整named_outcomes的3项目前缺真实descriptor能力，保留在分母。

正式ref证据：`compressed-chains/09_C311-CUMULATIVE/evaluation/evidence/20261005044136-90612-10583454-candidate`，3538秒，cleanup0；独立审计为该目录 `independent-final-full-score-audit.json`。B证据：`20261005044136-90613-297095285-candidate`，2885秒，cleanup0；独立旧范围审计为该目录 `independent-final-old-scope-audit.json`。

两个运行同bundle `2db11b41667196e69a4cb64b347846b1f20fed69036f09b7bf050fcdac6b0fdf`；case/runner/source workorder/DAG/权威annex/mock源码身份核对通过，3616唯一回执与算术成立。各自96个安全观察文件哈希核对，原始sentinel和JWT/私钥模式0hit。live私有目录0700、descriptor0600，ref捕获4个已执行profile（12实际凭据）在当时3418公开文件精确0hit；后续profile在cleanup后不可回溯精确凭据，只有保存的sentinel/pattern核查，不能声称全局秘密证明。

ref适用99.86%排除了22SKIPPED，active-DAG100%仅包括active合同；均不能替代严格99.25%。B选择全部1033旧case，summary为DIAGNOSTIC_NOT_FULL_EVIDENCE，正式DAG分数为空；严格旧范围3597包括18SKIPPED，适用99.80%不能替代99.30%。

09ref已精确同步10B；lineage v21全部9对验证通过，09ref/10B树哈希为 `041f00a0e2578c418d1e2556e6ed6de6d1e94e4a7ba34d445c98ad8856b309d1`。09B仍精确等于08ref。没有改写先前节点历史分数。任何定向复核另列，不替换正式全量结果。

## 全量保留失败与跳过分类

ref5FAIL：`base.active-services`旧精确两个服务假设与owned mock第三服务冲突；`cov90.data.export.unsupported.status.217/.error.218`旧DATA13.3要求service-requests404，而当前workorder1.3/权威annex3.14新增该实体，真实签名200符合当前需求，冲突仍计FAIL；`late.web.brand-preview-768`真实浏览器等待#publication-ready不可见，归因未决；`late-09_c311-cumulative-callback.replay`重复回调记录/审计不变关系失败，签名/版本/顺序通过、descriptor前后hash稳定，需独立诊断。

22SKIPPED含18继承既有条件限制、1个brand-history主观察PASS后恢复失败转换BLOCKED（adapter吞掉恢复具体exception），以及当前mapping/mail/named_outcomes3项缺真实descriptor能力。不能把全部跳过都解释为缺OS客户端。

B7FAIL包含5结构/文档版本冲突：active-services、当前配置48覆盖08B45、FED/RPT/WEB三个common delivery-notes.trace固定读取当前09 workorder，08notes9.1–9.4在08有效但当前不存在。B保持上一ref、不添加当前功能、不排除失败。另2个是真实浏览器失败：content-draft访问/admin/content?key=HOME连接被重置，content-history的#publication-ready不可见，两项restorationFAIL，未证明是否瞬时，不能归类文档问题。

正式结果保留3589PASS/5FAIL/22SKIPPED。原生Go/浏览器及后续同freeze定向诊断不拼入全量PASS；权威附录已存在，但fixture/source哈希、有限19断言与整个附录语义认证分别报告。

后续评测修复提案保存在09 `evaluation/review/C311-next-bundle-review-followups.json`，仅review，未应用新bundle：owned mock服务采样、callback裸entity_id改为受验证的typed filter、当前导出条款覆盖旧负例、恢复exception证据保留。所有正式FAIL/SKIPPED保持原样。

## 同冻结版本定向诊断（不改正式分数）

完整两轮cleanup后，使用相同bundle分别复核。ref诊断 `20261005054233-55254-1473716092-candidate` 共9PASS（3生命周期、brand-history、brand-preview-768、callback4断言），0FAIL/0SKIP/3607NOT_EVALUATED，cleanup0、90秒；恢复成功。它证明单次目标观察成功，不证明完整运行稳定，完整ref仍3589PASS/5FAIL/22SKIP，current仍15/19。

B诊断 `20261005054233-55255-324841732-candidate` 共4PASS（3生命周期、content-history）、1SKIP（content-draft主观察成功后fixture恢复失败），0FAIL/3611NOT_EVALUATED，cleanup0、94秒。不能说B两个browsercase全部通过。完整B仍7FAIL/18SKIP。诊断版本/源/安全/回执审计保存在09 review/C311-same-freeze-targeted-audit-20261005.json；未应用评测提案或新的bundle。

## current19重建的具体验证和安全终检

保持原全部1039case对象和19current assertion对象不变，没有删断言或放宽matcher。补齐真实mapping确认提交/共享durable记录、actual CivicWorks映射、异步accepted durable mail与实际SMTPdelivery_key关系。callback replay必须读取真实HTTP200且非空、只属于目标实体的审计，不接受相同错误响应假PASS。

named-outcomes实际执行并保存24个固定源结果：15JSON错误、4SMTP错误回复、5正常结果。独立核对24个名字无缺失/重复，actualstatus及actualoutcome都匹配固定目录；其中19个HTTP消费者观察、5个SMTP真实STARTTLS/auth协议观察。fixture admin authority仅用于私有准备/恢复，不给product/browser；SMTP观测不是HTTP控制echo。一个outcomes断言含24子观察，仍不更改19断言分母。

第一个current版本3c7d...也19/19，但live扫描发现公开Compose环境保留私有SMTP用户名元数据；它不是密码/token泄漏证明。原版本完整归档后，仅精确遮盖C311_SMTP_FAULT_USERNAME，3个实际shell redactor回归证实generic business username保留，并用修后434a...重新执行全部6case。首轮证据和限制保留，不用首轮通过数替代最终版本。

最终常驻内存collector捕获全部4个private profile，26个实际私有凭据字符串（含SMTP用户名/密码、workflow secrets/tokens、Bearer原token及session/cookie），对最终公开文件精确匹配0hit；私有TLS证书/key原内容及JSON转义内容0hit。私有目录0700、profile/context及TLS文件0600。原始值只在内存，不保存或输出；终检报告为最终evidence/independent-continuous-private-credential-audit.json。安全模式/哨兵0hit及12个真实mock源码SHA、91个manifest artifact、workorder/DAG/权威annexhash均独立核对通过。这些检查不给业务PASS信用，也不构成一般性无秘密证明。

补充索引008=C311-CURRENT-CONTRACT-AUDIT-008，009=C311-REAL-EXTERNAL-JOURNEYS-009。重建前及修复前归档均可恢复原冻结版本。最终lineage v22真实全部9组邻接树相等，09ref/10B为`c2f0318d2273e79bc6b5411d7f0b1359d8a406c601a5cc39caac30de7afd278e`。旧lineage哈希与部分当前磁盘节点不同，本轮只同步09→10B，不解释其他既有改动来源或宣称其他历史运行仍与当前源码相同。其余节点历史结果不改写。
