# FIN-EVAL-BOUNDARIES-001：最终评测的来源与观察边界

唯一索引：FIN-EVAL-BOUNDARIES-001。适用节点：11_FIN-CUMULATIVE。

本记录是评测观察程序及来源整合说明，不增加客户业务要求。现行来源为 `specification-first/episodes/C311-REF-FIN/R/work-order.md` 和 `annexes/final-delivery-contract.md`。旧 compressed FIN 的 source-clause 说明是历史输入：其中将 manifest 称为作者侧选择，不能覆盖现行 annex 第 1 节的明确 MUST。旧脚本原件保存在本节点 `evaluation/history/legacy-before-workorder-pipeline/`。

## 来源、判断与 DAG

主 workorder 31 个唯一定位点独立计数；累计主来源按 `task_id + locator` 去重。annex 42 项采用 `11_FIN-CUMULATIVE::FIN-ANNEX` 的独立来源命名空间，有自己的 source → DAG → assertion → case 反向账本，独立报告覆盖率，不混入主文件分母。原第 3.1 条的“所有适用 annex”是聚合义务：具体子条件仍须分别判定，挂有一个 case 不证明聚合条件全满足。

| 补充/观察 | 原始来源 | DAG 节点 | Case/断言 | 方式与范围 |
|---|---|---|---|---|
| 文件清单检查 | 主 3.1；annex 1.2–1.10 | FIN-FIN-MANIFEST | fin-manifest.* | Exact/Invariant/Relational；仅根 DELIVERY-MANIFEST.tsv 自身排除，嵌套同名文件必须计入；检查 UTF-8、表头、相对路径、排序、唯一性、全部 regular 文件与真实 SHA-256 |
| API/client 一致 | 主 3.2–3.3；annex 2.1–2.3 | FIN-FIN-GENERATED | fin-generated.published/operations/no_phantoms/client | Normalized/Relational/Invariant；独立请求真实运行产品，检查已知方法/路径、所有静态 GET 是否识别、客户端声明与公共定义。动态子路径/完整类型语义未认证，保留 partial |
| 词汇/翻译/help | 主 3.3；annex 2.4–2.6 | FIN-FIN-GENERATED、FIN-FIN-BROWSER | fin-generated.vocabularies/help/translations；fin-browser.* | 实际 HTTP 与真正浏览器选择 EN/ES/VI、打开帮助并比较可见内容/回退及所用键。只忽略词汇顺序，不忽略业务值；未遍历全部浏览器键，保留 partial |
| 再生成 | 主 3.2–3.3；annex 2.3、2.7、4.2 | FIN-FIN-REGENERATION | fin-regeneration.* | 在隔离的候选副本执行声明的生成操作，连续两次输出应等价；损坏生成物后检查必须非零；不比较候选与 reference 源码 |
| 验证命令 | 主 3.7；annex 4.1–4.6 | FIN-FIN-VERIFICATION | fin-verification.* | 运行非交互验证，读取真实产品；将必需端点指向本地不可用地址时须非零。时间耗尽为未观察完成，不能替代非零产品结果 |
| 交付记录 | 主 3.6、4.1–4.4；annex 1.1、1.11–1.16、4.3、4.7 | FIN-FIN-NOTES | fin-notes.* | 记录明确命令、有效条款编号、输入和限制；文档自述不证明对应功能通过；输入/限制穷尽性仍 partial |
| clean/migrated/restart/outage | 主 3.4–3.5；annex 3.1–3.11 | 原 LATE-LATE-10_OPS-CUMULATIVE-* | 原 late-10_ops-cumulative-* | 重新在 11 候选执行实际继承操作，沿用原 stable assertion ID 与继承分数归属；没有复用 10 的 PASS 回执或重复计分 |

生成物路径与 `./generate --check/--write`、验证操作适配是当前公开实现的观察映射，可在其他实现中替换 adapter。默认绑定在 `evaluation/runtime/late/fin/default-profile.json`，也可用独立 `FIN_EVALUATOR_PROFILE_JSON` 指定同格式的其他路径、命令参数、服务文档路径和浏览器选择器；dispatch 会绑定该文件的运行前后 SHA。具体文件名、OpenAPI/TypeScript/JSON 格式、脚本名、语言或代码结构不是新增业务约束。不同格式须补 adapter，标 `needed_capability` 与 BLOCKED，不能把默认 profile 找不到文件当产品违反固定文件名。物理产品根的交付清单与客户要求自身对应；源码树相等仅用于用户要求的 B 继承检查，绝不充当功能评测。

## 安全与权限观察范围

主 2.5 和 annex 4.6 含广泛禁止秘密、mail body、attachment body 的文字；继承来源另有合法授权下载/预览行为。当前采用更具体的授权交付来源来执行授权下载，同时检查非法权限请求不可取得内容；这一来源整合边界显式保留为 partial，不能声称全量 body 禁令已经验证或无条件豁免原文。

FIN 本地 helper 只公开布尔、状态、类型、计数、输出长度与哈希。私有原始命令输出在内存中用本轮实际 runtime 密码、SMTP 用户、token、secret 等逐值检查，另查 JWT/private-key 模式。完整运行的独立 private collector 在工作目录存在期间捕获真正 runtime 凭证并检查所有公开证据。模式/有限真实值扫描均不是“所有响应永不泄密”的语义证明；未构造或观察的邮件/附件内容不会凭空记作已测试。

所有清理仅限本次创建的隔离目录和 owned process group。命令启动新进程组，预算耗尽后有界 TERM/KILL 清理其子孙进程，不终止外部进程。预算是评测停止条件，不增加产品 SLA。缺 Playwright/Chromium 属于 fixture BLOCKED；已启动真实浏览器后的产品断言不成立为 FAIL。

## 输出与验收限制

case90 统计具体执行断言的直接来源关联，主当前与累计须严格超过 90%；annex 分母单列。完整 MUST 断言闭包仍须另外审查，partial 不因 case90 达标而清零。最终 ref 全量与 B 旧 scope 分别运行、保留各自 run/source/bundle 指纹；最终分数含 FAIL/SKIPPED，禁止与历史或定向运行拼接。

唯一当前清单：本节点 `evaluation/review/FIN-case-list.md`、`FIN-source-assertion-ledger.json`、`FIN-annex-assertion-ledger.json`；每次配置变更必须重建，不手工填充覆盖率。

## 首轮诊断修正记录

首次当前诊断有 31 条当前断言，29 PASS、2 FAIL（93.55%）。`fin-generated.published` 的默认服务文档路径错误绑定为 `/runtime/api/docs`；实际公开服务为 `/api/docs`，此次仅修正 adapter，不新增产品路径要求。首次证据保留，不作为修正后分数。

`fin-generated.no_phantoms` 不能将真实资源尚不存在的 404 当不存在的路由。业务资源 404 只有同时满足以下条件才算实际识别：生成定义明确声明该 GET 的 404；真实响应为带非空 message、retryable=false 的 typed NOT_FOUND；与实测未知路由 GET 错误不同；同路径未声明方法返回 typed METHOD_NOT_ALLOWED 405，而未知路由的同一方法实际返回 404。该差分检查不创建业务资源，不接受仅凭文档自述的 404。认证先行、动态路由及完整类型语义仍 partial。独立负校准包含文档列 404 的 typed phantom GET，仍须判 FAIL。

首次完整运行当前 27/31，帮助及三浏览器断言失败，不能用干净部署诊断的 31/31 替代。annex 2.5–2.6 要求 generated catalogue 包含实际浏览器使用的键；SYS/WEB 允许管理员合法修改 published help。将编译源默认文本与运行时已发布文本作 Exact 比较，超出来源要求。修正后保留全部发布状态：实际 HTTP 的 help_key/context_key 必须在生成目录中，locale/content_language 合法，English fallback 必须等于当时真实 EN 请求；浏览器可见内容必须严格等于本次实际 API 返回文本。生成目录仍覆盖实际使用键，未知键和 DOM/API 文本不一致均 FAIL。浏览器异常记录安全阶段/异常类，已完成的语言检查维度不会因稍后帮助超时被错误覆盖。

再生成默认 adapter 对五项 artefact 比较实际字节 SHA-256，属于严格确定性观察，尚未实现 ID/时间戳/字段顺序的语义 normalization；其他实现需要适配，不能据此宣称异构实现通用。

## 最终运行回执

第二轮正式 ref 为 3646 PASS、6 FAIL、19 SKIPPED / 3671（99.32%），当前 FIN 31/31（100%）；B 旧 scope 为 3611 PASS、11 FAIL、18 SKIPPED / 3640（99.20%），新增 31 条 NOT_EVALUATED。两轮 cleanup=0，仍保留残余 FAIL 对应 exit 10。第二正式是在累计合法发布状态仍存在时执行，未重置数据库来伪造默认状态，未使用定向诊断拼分。首轮额外 OPS restore 八项准备 SKIPPED 在第二轮真实执行通过；第二轮 ref 的一项额外 SKIPPED 是 WEB publication 测试恢复失败，仍在全分母。

安全审计保留字面命中：全程采集器最终 52 个运行凭据候选、0 literal hit；中途 expanded 最终 54 候选，raw literal ref330/B336。仅两额外候选与前者集合不同：明确未经认证的无效测试 bearer 输入，以及未注入实际 app 的 macOS SECURITYSESSIONID。ref329/B336 命中来自前者，ref1来自后者；不当作已签发产品凭据，也不删除字面命中或对有效 synthetic secret 作全值豁免。expanded 仅证明所获文件，实际保留的 startup variant 文件是 604/606，无法证明此前已删除变体均采获。runner 退出后以实获值扫描，并由独立公开文件库存 SHA 复核同字节稳定；完整 body/秘密语义闭包仍未认证。

最终独立回执在本节点 `evaluation/review/FIN-final-{ref,B}-score-audit-20261005.json`、`FIN-final-independent-audit-20261005.json`、`FIN-final-{ref,B}-privacy-source-classification-20261005.json`、`FIN-final-public-inventory-stability-20261005.json`。case90 仍为主当前 28/31、累计1835/2015、annex40/42；逐继承来源 CMP88.93%、C31189.74%，未宣称各来源单独均达90%。
