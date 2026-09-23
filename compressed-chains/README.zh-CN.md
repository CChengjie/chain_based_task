# 压缩链条验收包

本目录把原 55 个节点压缩为 11 个累计验收对象。每条链只保留累计 B/ref-answer、累计 evaluation 汇总材料、脚本和报告；不在累计包内重复保存逐节点目录。

## 当前状态

| 链条 | 压缩包 | B/ref 代码 | 当前状态 |
|---|---|---|---|
| FND | `01_FND-CUMULATIVE` | B/ref 占位 + 五节点 evaluation | 需求和验收材料已整理进包内；FND-01..05 代码仍未物化，B/ref 仅为明确状态的 Greenfield 占位 |
| SYS | `02_SYS-CUMULATIVE` | 有 | 统一实体目录 |
| DATA | `03_DATA-CUMULATIVE` | 有 | 统一实体目录 |
| CMP | `04_CMP-CUMULATIVE` | 有 | 统一实体目录 |
| AUT | `05_AUT-CUMULATIVE` | 有 | 统一实体目录 |
| FED | `06_FED-CUMULATIVE` | 有 | 统一实体目录 |
| RPT | `07_RPT-CUMULATIVE` | 有 | 统一实体目录 |
| WEB | `08_WEB-CUMULATIVE` | 有 | 统一实体目录 |
| C311 | `09_C311-CUMULATIVE` | 有 | 统一实体目录 |
| OPS | `10_OPS-CUMULATIVE` | 有 | 统一实体目录 |
| FIN | `11_FIN-CUMULATIVE` | 有 | 统一实体目录 |

## Specification-first 候选包

`../specification-first/` 按 specification-first 方式提供自包含 episode，当前暂定参考边界包含按现有链表构造的 `C311-REF-FND`、`C311-REF-SYS` 和 `C311-REF-DATA`。这些参考构造不决定任务划分；任务划分由负责该工作的标注者维护。每个 task commit 自包含，其候选输入仅为 `B/`、`R/`、`runtime/` 和 `annexes/`；`authoring/` 和 `ref-answer/` 是作者材料。该目录不包含评测脚本，也不修改本目录的既有评测材料。

## 物化规则

每个完整压缩包必须包含：累计 `B/`、累计 `ref-answer/`、`evaluation/source-traceability.md`、`evaluation/playwright.md`、`evaluation/check-flow.md`、`evaluation/expected-results.md`、可执行验证脚本及中文报告。没有候选代码时只能建立规范包，不能报告 PASS/FAIL。

## 累计关系

```text
01_FND-CUMULATIVE -> 02_SYS-CUMULATIVE -> 03_DATA-CUMULATIVE -> 04_CMP-CUMULATIVE -> 05_AUT-CUMULATIVE -> 06_FED-CUMULATIVE -> 07_RPT-CUMULATIVE -> 08_WEB-CUMULATIVE -> 09_C311-CUMULATIVE -> 10_OPS-CUMULATIVE -> 11_FIN-CUMULATIVE
```

数字前缀是方案文档中的展示/阅读序号，不改变各包 `provenance.yaml` 中声明的真实依赖关系；该关系是 DAG，不能将目录排序解释成唯一的 B 继承链。目录已统一为编号命名，不再保留重复的无前缀实体目录或符号链接。

顺序必须服从权限、数据、认证、状态和集成依赖；不能把不存在的后续代码复制成 ref-answer。

## 来源类型与链关系

Project Contract 的跨 chain 切片由两个机器可读文件定义：

- `project-contract/chain-relations.yaml` 是唯一的关系边清单，包含 `from_chain`、`to_chain`、`relation`、条款选择器和验证义务；
- `project-contract/effective-requirement-slices.yaml` 是每条 chain 的有效条款切片，按 `introduced + inherited_closure + extended - superseded` 计算；
- `tools/verify-contract-slices.mjs` 检查条款选择器、关系类型、chain 端点和合同 ID 标注是否有效。

因此，需求表中的 `Chain Relation` 只是人类可读的关系类型；不得把它当成完整的依赖边。真正的目标 chain 和条款集合必须回到上述两个文件核对。

`derivation_kind` 和 `chain_relation` 是两个不同的字段，不能混用。

`derivation_kind` 说明一条 Project Contract 条款是怎样从需求形成的：

```text
DIRECT              原始需求基本就是这条行为
REFINEMENT          原始需求有这个意思，但合同写得更具体
INTERFACE_BOUNDARY  为统一 API、外部服务或评测接口补充的边界
AUTHOR_DERIVED      原始需求中没有找到，属于作者推导
```

`chain_relation` 说明这项能力和 chain 之间是什么关系：

```text
INTRODUCES       当前 chain 首次引入能力
INHERITS         当前 chain 继承前序能力
EXTENDS          当前 chain 扩展已有能力
SUPERSEDES       当前 chain 替换旧规则
DEPENDS_ON       当前 chain 依赖其他 chain 或外部合同
INTEGRATES       当前 chain 建立外部或跨系统集成
REGRESSION_GATE  当前 chain 对已有能力做回归验证
FINAL_GATE       当前 chain 做最终覆盖或发布门禁
```

例如：

```yaml
contract_id: EXTERNAL-3.2.1
derivation_kind: REFINEMENT
chain_relation: INTRODUCES
```

含义是：这条 contract 是对原始需求的具体化，并且由当前 chain 首次引入。`REFINEMENT` 不能替代 `INTRODUCES`，`INTRODUCES` 也不能说明条款来自哪里。前者属于来源和推导信息，后者属于 chain 之间的依赖和交付关系。

需求表、Project Contract、行为合同和 evaluator 必须沿用同一组字段语义；如果条款没有原始需求依据，应标记为 `AUTHOR_DERIVED`，不能因为 ref-answer 已经实现就把它改成客户需求。

## UI 实现状态

当前已将可直接验收的浏览器界面加入 `05_AUT-CUMULATIVE`、`04_CMP-CUMULATIVE`、`09_C311-CUMULATIVE`、`07_RPT-CUMULATIVE` 和 `08_WEB-CUMULATIVE`：这些包的 B/ref-answer 均可启动，页面通过 `page.goto` 操作表单，并对照同包 API 断言结果。其余链条仍以 API/运行时验证为主，不能把 `UI_NOT_AVAILABLE` 当作通过。

这里的轻量 UI 是压缩链条的可运行验收面，不冒充完整 Corteza Vue 产品。若论文要求证明完整 ref-repo 的视觉和响应式一致性，仍需按依赖闭包物化 `client/web`、`lib/vue`、`lib/js`，单独构建 compose/admin/workflow/reporter，并增加真实前端部署矩阵。

所有链条共用的独立外部客户 Mock 已物化在 `external-customer-mock/`。它包含 PostgreSQL、CivicWorks、地图、邮件、身份、工作流、日历和对象存储边界，以及隔离的 reset/fault/snapshot 控制面。映射和启动说明见 `external-customer-mock/README.zh-CN.md` 与 `external-customer-mock/CHAIN-INTEGRATION-MATRIX.zh-CN.md`。FND-GF 可以启动该栈但不要求业务调用；后续链条按矩阵逐步启用。

## 统一验收规则

每条 Brownfield 链的定义为：`B(L)=前一累计检查点`，`ref-answer(L)=B(L)+本链需求增量`。唯一的 Greenfield 起点是 `01_FND-CUMULATIVE`。每个链目录都包含 `B/`、`ref-answer/`、条款溯源、检查流程、预期结果和可执行脚本。

“外部已对接”必须同时有：运行时 URL/凭据读取、真实 HTTP consumer 请求、Mock 响应改变产品状态，以及产品状态与 Mock snapshot/delivery/callback 的关联证据。单独的 `go test`、固定 JSON、环境变量声明或 Mock 自身 contract PASS 均不构成对接通过。

## 当前修复结果

2026-09-17 已完成第一轮真实外部集成修复：

- SYS/FED：OIDC discovery、token endpoint、issuer 校验；Mock 不提供 SAML，因此不虚构 SAML 通过。
- DATA/C311：CivicWorks 创建、Bearer/run-id、幂等、409/503、HMAC callback、事件去重和版本控制。
- CMP：对象存储附件上传及数量/大小/MIME/Base64 校验。
- AUT：workflow OAuth/action 和 mail capture。
- RPT：外部工单驱动报告、RFC4180 CSV、object 存储和 mail 分发。
- WEB：真实请求提交 UI、登录、语言切换、状态查询。
- OPS：callback 重放与 delivery 观测。
- FIN：identity → request → CivicWorks → callback → workflow → mail → report → snapshot 闭环。
- 所有 02–11 Compose 默认接入同网络 `customer-mock`，不再依赖 `*.example.invalid`。

已验证：10 个 ref-answer `go test ./...` 全部通过；DATA 3/3、C311 4/4、OPS 4/4、RPT 2/2、FIN 6/6 外部脚本通过；CMP/AUT 外部集成通过；legacy PostgreSQL seed、迁移重放、回写和重启保持 `3/3 PASS`；WEB Chromium UI `5/5 PASS`。

## 运行入口

在仓库根目录执行：

```bash
# 单链 API/行为回归
node compressed-chains/03_DATA-CUMULATIVE/evaluation/run-playwright.mjs

# 真实 external-customer-mock 双进程验证
node compressed-chains/09_C311-CUMULATIVE/evaluation/run-external-integration.mjs
node compressed-chains/11_FIN-CUMULATIVE/evaluation/run-external-integration.mjs

# 浏览器 UI
node compressed-chains/08_WEB-CUMULATIVE/evaluation/run-ui-playwright.mjs

# PostgreSQL legacy
node external-customer-mock/evaluation/legacy-postgres.mjs
```

脚本结果写入对应链的 `evaluation/artifacts/`。链级 `README.zh-CN.md` 和 `evaluation/` 文档只描述该链的条款与执行细节；本文件是压缩链总入口。

## 尚未完成的最终门禁

以下不能由当前 API/双进程结果替代：FIN clean-install 与 already-migrated-baseline 全量回归、所有指定浏览器家族矩阵、人工 WCAG 复核，以及最终条款 coverage ledger（继承回归只能计分一次）。
