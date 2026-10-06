# FIN 最终完整评测结果（2026-10-05）

第二次同一冻结版本的正式运行达到本轮目标：ref 全声明 **3646/3671 = 99.32%**，新增 FIN **31/31 = 100%**；B 旧系统范围 **3611/3640 = 99.20%**。跳过项保留在分母，未拼接不同运行的通过项。

| 对象 / 范围 | PASS | FAIL | SKIPPED | 分母 | 通过率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ref 完整声明 | 3646 | 6 | 19 | 3671 | 99.32% |
| ref 新增 FIN | 31 | 0 | 0 | 31 | 100% |
| ref 旧系统 | 3615 | 6 | 19 | 3640 | 99.31% |
| B 旧系统诊断 | 3611 | 11 | 18 | 3640 | 99.20% |

B 新增 31 项为 NOT_EVALUATED，B 是 `DIAGNOSTIC_NOT_FULL_EVIDENCE`、`full_evidence=false`，不存在 3671 项完整正式 B 分数。ref 仍为 `CANDIDATE_FAIL`，两运行退出码均为 10，cleanup 均为 0。达到 95% 不代表所有断言通过。

## 版本与证据

- ref：`compressed-chains/11_FIN-CUMULATIVE/evaluation/evidence/20261005145243-49628-406827543-candidate`，3248 秒。
- B：`compressed-chains/11_FIN-CUMULATIVE/evaluation/evidence/20261005145244-49788-17293236-candidate`。
- 独立最终审查：`compressed-chains/11_FIN-CUMULATIVE/evaluation/review/FIN-second-full-independent-audit-20261005.json`，核验 102 个冻结 artifact 的身份/源绑定、唯一声明断言、计分回执与 cleanup。
- 最终 bundle：`58ff97ce74c0c5778aba890bc7fc8c2d70454099292b9b03a6ed3bd5e164cf1e`。
- ref 产品：1265 个文件，树 SHA-256 `5a007f710ef029642be1c26c074f730b5e0bf51d3794f15a71d356335eb4103a`。
- 11B 与 10ref 各 1251 个文件，逐项字节一致，树 SHA-256 `5a7d959f975cba8eefce6dafd88843bfffb122a90b44149dd1f1b27f56f9598f`。
- lineage v24 核验 22 棵树、10 个 ref→后继 B 对，前 20 个树 pin 和 summary 01–10 记录逐值保留。v23 已归档。

加权 active DAG 分数为 100，适用断言分数为 99.84%；它们与全声明 99.32% 是不同分母，不能称为完整 100%。最终隐私专门审查已完成，详见下方有限范围的安全回执；它不证明任意秘密均不存在。

## 残留失败与跳过

ref 保留六项失败：`base.active-services`、`prod.notes.valid-provisions`、`cov90.data.export.unsupported.status.217`、`cov90.data.export.unsupported.error.218`、`cov90.aut.notes.source-locator-validity.604`、`late.web.language-after-login`。19 项 SKIPPED 均有前置条件阻塞，保留原回执，不算 PASS。

B 保留 11 项失败，包含共同的 service、notes locator、DATA 不支持格式项，以及 FED/RPT/WEB/City311/OPS 继承交付说明 trace 和 `late.web.content-selected`；18 项 SKIPPED 均保留在旧范围分母。新 FIN 不作为 B 应实现的功能计入 B 旧功能成绩。

## 覆盖与语义限制

| work order 关联口径 | 直接 case 关联 | 定位点总数 | 比率 |
| --- | ---: | ---: | ---: |
| 当前 FIN 主文件 | 28 | 31 | 90.32% |
| 累计主文件 | 1835 | 2015 | 91.07% |
| FIN annex | 40 | 42 | 95.24% |

累计总体超过 90%，但按继承单来源分别统计 CMP 88.93%、City311 89.74%，尚未各自达到 90%。定位点关联不是所有业务边界的完整验证。动态 API 家族嵌套操作、字段 schema、全部浏览器键语义、完整 WCAG 与所有 source/annex 语义尚未认证。DAG 仍包含 partial/deferred/planned，active 分数不替代这些缺口。

## 历史与修复范围

首次正式 ref `20261005134515-64934-268775423-candidate` 为 3633 PASS / 12 FAIL / 26 SKIPPED，新 FIN 27/31。这个失败记录保持原样；干净部署 31/31 没有替代它。

第二次冻结前修复了真实 AUT 16.2 YAML 八键兼容缺口；FIN 命令移到块外，累计真实出处与命令保留。评测窄修区别源默认目录与 SYS 管理员已发布内容：仍要求生成 key 闭合、真实 API 与浏览器内容一致，保持合法发布状态，未重置数据库来凑默认文案。错误 `/runtime/api/docs` 观察绑定已指向实际 `/api/docs`；业务 NOT_FOUND 与不存在的路由分别检查。见 [FIN-GENERATED-DELIVERY-002](FIN-GENERATED-DELIVERY-002.md)。

本报告的成绩仅来自第二次完整同版运行，未将历史、干净诊断或负向校准的 PASS 合并。未提交 Git commit。

## 最终安全回执范围

全程 collector 在 ref、B 各取得 52 个实际候选值，扫描 0 hit。保留中途启动的 expanded 扫描：最终各取得 54 个候选值，ref 330、B 336 个 literal hit 原样保留。ref 其中 329 个来自明确无效 Bearer 的负向授权测试输入，另 1 个来自未注入应用的 macOS `SECURITYSESSIONID`；B 的 336 个均为上述无效负向输入。分类依据是精确来源，未做全值豁免，也没有将 raw hit 改写为零。

- [ref 来源分类回执](../../compressed-chains/11_FIN-CUMULATIVE/evaluation/review/FIN-final-ref-privacy-source-classification-20261005.json)
- [B 来源分类回执](../../compressed-chains/11_FIN-CUMULATIVE/evaluation/review/FIN-final-B-privacy-source-classification-20261005.json)
- [运行结束后公开文件库存稳定性](../../compressed-chains/11_FIN-CUMULATIVE/evaluation/review/FIN-final-public-inventory-stability-20261005.json)

variants 仅实际取得 604/606 两个文件；expanded 的中途启动时间和候选范围保留说明。原全程 collector 捕获八个 profiles，原回执、expanded 结果与分类回执均保留。独立库存审查核对 runner 退出后文件库存摘要稳定。以上只覆盖实际取得值与已扫描文件，不宣称完整秘密或全部响应 body 的语义闭包。
