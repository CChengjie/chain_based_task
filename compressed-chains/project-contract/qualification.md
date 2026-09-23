# Project Contract Qualification Notes

这份文档是六份 `project-contract` 的唯一资格审查说明；不把审查结果拆成重复的索引、脚本或旁支清单。合同正文保留本地条款号，跨文件引用使用下面的全局前缀：

| 文件 | 全局前缀 | 条款 ID 示例 |
| --- | --- | --- |
| `city311-system-specification.md` | `SYS` | `SYS-1.1.1` |
| `runtime-and-delivery-contract.md` | `RUNTIME` | `RUNTIME-2.1.1` |
| `platform-boundaries.md` | `PLATFORM` | `PLATFORM-3.1.1` |
| `city311-domain-contract.md` | `DOMAIN` | `DOMAIN-2.1.1[service_request_status]` |
| `city311-http-api-contract.md` | `HTTP` | `HTTP-4.1.1` |
| `external-systems-contract.md` | `EXTERNAL` | `EXTERNAL-3.2.1` |

表格行使用父条款和稳定键，例如 `DOMAIN-2.1.1[service_request_status]`。这避免改写正文编号，也避免跨合同的 `1.1.1` 冲突。

## 相比初始复制版本的改动

初始版本来自 `C311-10task-projects` 的 `chore/specification-first-staged-artifacts` 分支，源提交为 `cbd90b3`。当前版本没有重写六份合同的业务规范内容，也没有改变原来的 `MUST/SHOULD/MAY`、枚举、API 行为或外部协议。改动仅用于来源追踪和审查：

1. 六份合同各自增加了全局前缀：`SYS`、`RUNTIME`、`PLATFORM`、`DOMAIN`、`HTTP`、`EXTERNAL`。
2. 637 个编号条款旁边增加全局 `ID`、`SOURCE` 和 `KIND` 标注。
3. 185 个规范表格行使用父条款加稳定键生成标注，例如 `DOMAIN-2.1.1[service_request_status]`；因此正文共有 822 个标注，但编号 provision 仍是 637 个。
4. `SOURCE` 标注了能够在 `original-requirements.md` 中核实的条款号；找不到可靠证据的条款明确标记为 `SOURCE: 没找到`。
5. `KIND` 区分 `DIRECT`、`REFINEMENT`、`INTERFACE_BOUNDARY` 和 `AUTHOR_DERIVED`，并对尚未完成人工裁决的条款加上“待审查”。
6. 新增本文件，集中记录来源规则、模态保持规则、跨合同一致性检查和 source-gap 裁决。

因此，这些改动不会把作者补充的接口细节伪装成原始客户需求，也不会改变合同本身的功能含义。

六份正文目前共有 822 个唯一 ID 标注，其中 637 个是编号 provision，185 个是规范表格行。表格行使用父条款加稳定键，因此不会与编号条款混淆；每个标注都紧邻原条款，格式为：

```text
<!-- ID: HTTP-4.1.1; SOURCE: 09_C311-CUMULATIVE/original-requirements.md:... §10.2.2 -->
```

`SOURCE` 只有在原始需求正文的规范模态和足够的语义片段都能对应时才写具体条款；其余条款写 `SOURCE: 没找到`。这表示当前证据不足，不能把合同条款冒充为原始客户要求。本轮逐条语义核对后，当前标注统计为：`DIRECT` 0 条、`REFINEMENT` 418 条、`INTERFACE_BOUNDARY` 186 条、`AUTHOR_DERIVED (待审查)` 59 条、`INTERFACE_BOUNDARY (待审查)` 159 条。已找到的来源都是经过合同重新组织或具体化的内容，因此暂不标为 `DIRECT`。

## 本次增量（来自 C311-10task-projects）

本次合并把 `CChengjie/C311-10task-projects` 提交 `ce44a56` 的合同增量并入六份正文。增量来自对实施规格草案 300 条编号条款的逐条核对，核对结果见同目录的 `implementer-specification-crosscheck.md`。

1. 新增 162 条编号条款：`SYS` 91、`RUNTIME` 19、`DOMAIN` 25、`HTTP` 25、`EXTERNAL` 2、`PLATFORM` 0。每条都带 `ID`、`SOURCE` 和 `KIND` 标注，格式与既有条款一致。
2. 其中 146 条能定位到原始需求条款，标为 `REFINEMENT`；11 条本地化读取接口标为 `INTERFACE_BOUNDARY (待审查)`；2 条构建边界条款、2 条交付声明条款与 1 条执行框架条款标为 `AUTHOR_DERIVED (待审查)`。146 + 11 + 5 = 162。
3. 两条既有条款按其来源条款收紧模态：`DOMAIN-5.1.3`（原始需求 9.3.3）与 `EXTERNAL-7.1.3`（原始需求 7.4.2）由 `MAY` 改为 `MUST`。这两处是向来源对齐，不是把 `SHOULD` 升为 `MUST`。
4. `DOMAIN-2.1.1` 增加 `language` 词汇行（原始需求 15.1.1）。
5. 既有 822 条标注全部保留，未改写任何既有条款正文、模态、枚举或外部协议。正文标注总数由 822 增至 986，其中 162 条为新增编号条款，2 条为新增规范表格行。

`DIRECT` 计数不变：本次新增条款同样是对原始需求的重新组织或具体化，因此最高只标 `REFINEMENT`。

## 来源和派生规则

| 合同范围 | 原始需求来源 | 当前判定 |
| --- | --- | --- |
| `SYS`, `RUNTIME` | `compressed-chains/*/original-requirements.md` 的 Chapter 1-15；对应实施规格源为 `implementer-specification-draft-2026-08-23.docx` | `DIRECT` 与 `REFINEMENT` 混合，必须按条款核对，不能按文件整体推断 |
| `DOMAIN`, `HTTP` | 实施规格的领域、API、状态、验证、错误和可观察结果条款 | `DIRECT` 或 `REFINEMENT`；统一字段名、错误码和表示属于 `INTERFACE_BOUNDARY` |
| `PLATFORM` | 实施规格中关于 Corteza 边界、兼容性、权限和资源行为的条款 | `REFINEMENT`；未在原始需求中出现的 platform API 细节为 `AUTHOR_DERIVED` |
| `EXTERNAL` | 实施规格的集成条款、`evaluation/source-clauses.md` 和声明的 fixture 约束 | 协议细节必须单独标 `INTERFACE_BOUNDARY`；没有上游条款的内容为 `AUTHOR_DERIVED` |

每个原子条款的审查记录采用：

```text
<GLOBAL-ID> -> <original-requirements 条款或 RFP 条目> ; <DIRECT|REFINEMENT|INTERFACE_BOUNDARY|AUTHOR_DERIVED>
```

当前 source mapping 的状态是 `PARTIALLY_VERIFIED`。本轮逐条语义核对后，已有 604 个条款或表格行能回到原始需求条款；最终保留了同问题判定、分页边界、工作流目标 API、重开规则、身份验证、邮件、日历和持久化等明确映射，同时撤回了原文未完整支持的 CivicWorks 工作单协议细节、CivicWorks 重放/回调时序、身份配置管理、cookie 强制使用、自动化版本选择和租户范围回退推断。对原始规格明确声明“由 CivicWorks companion contract 规定”的协议细节，本轮没有用该委托条款冒充具体协议证据，仍保留 source gap。剩余 218 个 `没找到` 条款仍需人工查阅 RFP、implementer specification 和相关 chain 的 `source-clauses.md`。只有能回到不可变原文定位且文字保持一致的条款才可标 `DIRECT`；对原文的可执行精化标 `REFINEMENT`；为统一开发/评测边界新增的路径、字段、错误码和 fixture 协议标 `INTERFACE_BOUNDARY`；没有上游授权的作者决定暂标 `AUTHOR_DERIVED (待审查)`，不能直接进入客户需求评分。

## 第二轮核实结果

已对正文中的 822 个标注执行结构和证据检查：

- 全局 ID：822 个，全部唯一；其中编号 provision 637 个、规范表格行 185 个；
- 引用格式、文件路径、行号和原始条款号：604 条全部有效；
- 引用条款与合同条款的 `MUST/SHOULD/MAY`：0 个模态冲突；
- 没找到的条款：218 条，均保留显式待审查类型，没有被伪装成 `DIRECT`；
- 时间格式、状态枚举、HTTP 错误、权限、幂等和重试：未发现合同文本之间的直接矛盾；
- CivicWorks、附件生命周期和 SCIM：仍保持 source gap，不计入已证明的客户需求。

因此，当前可以确认合同文件的 ID、引用格式和已补来源的模态标注没有结构性错误；不能把 218 条待审查条款称为已经由原始需求证明的规范。

## 第三轮语义核实及 source-gap 复核

本轮先按关键字定位，再回到原始条款核对主体、触发条件、结果和规范模态。随后对外部协议做反向复核：原文只说“由 CivicWorks companion contract 规定”、但没有给出具体协议内容时，不把这句委托关系当成字段、签名、错误码或重试规则的证据。仅仅“同一章节”或“代码已经实现”也不作为来源。父条款有可靠来源时，规范表格行继承同一来源并保留其稳定键。未能满足这些条件的条款继续保留 `SOURCE: 没找到`，避免把作者设计的内部平台能力误报成客户要求。

## 模态保持

合同正文中的 `MUST`、`SHOULD`、`MAY` 是规范强度。父条款的模态继承到其字母子条款和规范表格行，除非子条款明确收窄。不得把 `SHOULD` 升为 `MUST`，也不得把 `MUST` 降为 `SHOULD` 或 `MAY`。`Chain Relation` 不是规范强度，不能代替这些模态。

## 跨合同一致性裁决

在合同进入 chain requirement、B/ref-answer 或 evaluator 前，必须逐条检查以下共享不变量：

- domain vocabulary、状态和角色枚举只有一个有效定义；
- 协议时间使用 ISO 8601 offset，用户显示时间遵循 City311 的 ET 规则；
- API route、认证方式、权限判定、错误码、HTTP 状态和 retryable 语义一致；
- version、optimistic concurrency、idempotency 和 retry 不产生重复副作用；
- runtime secret 只来自配置，不能泄露给浏览器；
- platform、domain、HTTP 和 external contract 对同一行为不能给出冲突结果。

这些检查是语义审查，不由 ref-answer 代码自证；代码只能作为行为交叉比对材料，最终判定必须落到独立的 API/UI/持久化/fixture/log observable。

## Source gap 裁决

| Gap | 当前裁决 | 使用限制 |
| --- | --- | --- |
| CivicWorks companion protocol | `INTERFACE_BOUNDARY`，来源不足的字段和错误码仍为 `AUTHOR_DERIVED` | 在补齐外部协议来源和独立 fixture oracle 前，不得当作客户原始要求计分 |
| attachment receipt/expiry/cleanup | `AUTHOR_DERIVED`，除非能在原始实施规格找到对应条款 | 只能作为实现/评测假设，不能提升为 MUST |
| SCIM identity behavior | `AUTHOR_DERIVED` / `SOURCE GAP` | 不得因 ref-answer 已实现而自动纳入需求覆盖 |

因此，本阶段完成了 ID 规则、来源分类、模态规则和一致性裁决框架；逐条 mapping 仍以原始条款定位为准，未找到来源的条款必须保持显式的 `AUTHOR_DERIVED` 或 `SOURCE GAP` 状态。
