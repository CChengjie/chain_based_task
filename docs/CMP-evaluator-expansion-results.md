# CMP evaluator 拓展结果

**未达到用户要求的 95% 完整 workorder 可执行覆盖。** 累计来源已全部入图；case 关联、完整断言闭包和运行通过率分开报告，不能互相替代。

| 范围/指标 | 当前结果 |
| --- | --- |
| 累计 FND/SYS/DATA/CMP 来源 | 1157 个定位点 |
| 累计来源入图 | 1157/1157 = 100.0% |
| 累计有 Contract Node case 关联 | 300/1157 = 25.93% |
| 当前 CMP 来源 | 280 个定位点 |
| 当前 CMP 来源入图 | 280/280 = 100.0% |
| 当前 CMP 有 case 关联 | 173/280 = 61.79% |
| 当前 CMP 有精确来源 assertion | 62/280 = 22.14% |
| 当前 CMP 全部目标旧格式声明 active | 62/280 = 22.14% |

现在共 **148 个 case**；新增 **103 个 case、204 个 assertion**。累计投影共 584 节点：47 active、57 partial、480 deferred。旧 active 声明尚未经全量独立语义闭包审核。新增广义合同保留 partial，不用一个请求冒充整条规则。

新增矩阵覆盖数值/分页端点、八种 filter operator、五种页面 block、五种图表 aggregation、附件类型/文件名/数量/敏感分类/下载、评论长度/分类/排序/不可变关系、八种 custom-field type、模块破坏性变更、权限读取/修改、namespace import/export，以及真正解析 YAML 的 delivery-note schema。

修复了旧匿名管理员 grant、未绑定 seed password、缺少 capture 后发送空 ID 请求、delivery-note 双重 regexp escaping，以及同时要求 `/api/compose` 返回旧 DATA 404 与新 CMP 200 的矛盾。DATA17.2 的旧 declaration keys 由 CMP19.2 覆盖。所有原来源仍在分母，范围覆盖记录在 `source-precedence.json`；没有修改产品或用户 workorder。

## 实际执行

| 候选 | Run ID | case 聚合 | Atomic assertion | 新增 assertion |
| --- | --- | --- | --- | --- |
| reference | `20261002060402-31178-248364014` | {'passed': 68, 'failed': 72, 'blocked': 8} | {'PASS': 656, 'FAIL': 137, 'SKIPPED': 12} | {'PASS': 88, 'FAIL': 104, 'SKIPPED': 12} |
| baseline | `20261002060403-33316-301744093` | {'passed': 23, 'failed': 26, 'blocked': 99} | {'PASS': 436, 'FAIL': 180, 'SKIPPED': 189} | {'PASS': 4, 'FAIL': 11, 'SKIPPED': 189} |

两次完整运行均为 `CANDIDATE_FAIL`、退出 10，未出现配置或基础设施错误。报告保留实际 `role=candidate`，通过真实候选路径辨认 reference/B，没有改写为虚构的 release 结果。SKIPPED 明确记录 `BLOCKED_BY_FIXTURE`，没有当作 pass；B 缺少基础 Compose 夹具导致后继 assertion 未运行，不能把这些算作直接负向辨别证据。一个 case 失败也不证明它后面的全部来源都已验证。

reference 的旧格式加权分为 86.83，仅对 active 节点评分并排除 partial/deferred，**不是 workorder 覆盖率**。运行器的 `requirement coverage: 584/584 contracts` 只是 Contract Node inventory 计数。

## 未完成范围

- 测试实现尚未完整：各字段类型的 format/range/唯一性/引用、全分页关系、兼容 type 变更、各账户和模块 scope、完整 custom-field projection 与历史保持、完整 import/export 等价关系。
- 需要额外观测夹具：transaction commit 和 event 先后、失败事务无 event、物理附件字节未遗留、全部敏感内容在 logs/metrics/audit 的排除、真实 restart/recreate/reprovision 关系。
- reference 有真实 FAIL：新 page/chart/permission/custom-field/import/attachment 表现不符合部分原契约，保留原证据，不放宽期望。
- 未运行：reference 缺少 page/comment/attachment capture；B 缺少基础 Compose 产生的大量后继 blockers。
- 累计遗留：迁入 DATA 全量 source inventory，不代表 DATA 的其他 runtime cases 已在 CMP 执行；全部 annex 独立义务尚未完成审核。

`coverage-review.json` 和 `docs/CMP-workorder-gap-register.md` 逐定位点列出精确 assertion、case 和未关闭审核；`docs/CMP-evaluator-case-inventory.md` 给出新增断言的期望；补充说明唯一索引为 `CMP-EVAL-001`。

## 检查和版本

单一 `run.sh --validate-only` 通过；shared trace 0 error（控制 assertion 未绑定业务节点有 1 个提示）；fixture blocker 4 项回归、YAML parser/legacy-key negative 5 项回归均通过。最后两次运行前清理了 DAG serialization 行尾空格，最终报告 contract fingerprint 与当前定义一致；旧报告未回填。

DAG predecessor hash 是迁入时冻结的 DATA snapshot，不冒充后来的 whitespace-only 修订。最终 definition 文件在相应 evidence 目录留存，记录的 SHA 可复核；候选源码完整 revision/content 身份及全部语义闭包仍未认证。
