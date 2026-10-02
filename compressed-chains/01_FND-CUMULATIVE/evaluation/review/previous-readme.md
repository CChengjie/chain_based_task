# FND evaluation（PR3 同步后的校准）

本目录根据 `R/work-order.md` 和完整 Contract DAG 评测。PR3 最新 ref **尚未通过**：独立实测为 **71.05/100**，429 条业务断言中 345 PASS、84 FAIL；3 条运行控制 PASS。主分数只计 active 合同，不能代表全部要求已满足。

ref-answer 已逐文件同步并校验为 PR3 提交 `d64a1c92e55d56801f4b5a830958365c1b44ec31`（16 个文件）。只同步该子目录，未复制 PR3 的其他评测脚本；之后未修改 ref、B 或 work-order。来源及文件哈希见 [ref-sync.json](evidence/pr3-calibration-20260921/ref-sync.json)。

## 本 PR 的提交范围与输入依赖

本 PR 提交 `R/contract-dag.yaml`、本目录的评测程序与配置、校准摘要。PR2 同步的 `R/work-order.md` 和 PR3 同步的 `ref-answer/` 不在本 PR 中；旧文件迁往 `code-eval/` 的本地改动也未提交。

运行前需单独将 [PR2 提交 `737064d69d5565a7fe4f0e7849ceafa9539d6ea8` 中的 work-order](https://github.com/CChengjie/chain_based_task/blob/737064d69d5565a7fe4f0e7849ceafa9539d6ea8/specification-first/episodes/C311-REF-FND/R/work-order.md) 准备到本节点的 `R/work-order.md`，其 SHA-256 必须为 `75573fb5c226f3a1b35174276f040a99c7a932b0e32b4c262f9c020f1c5a14f5`。该输入固定为生成 DAG 时的版本，不能替换为 PR2 后续修订。复现下文 ref 结果还需单独准备上述 PR3 提交的 `ref-answer/`。仅检出本 PR 时，`--validate-only` 会因缺少 work-order 而失败；准备正确输入后才可运行配置校验和完整评测。`calibration.py` 的局部校准无需这两个外部输入。

Git 中仅保留 `evidence/pr3-calibration-20260921/` 顶层的校准摘要；原始请求、日志和配置快照保留在本地。摘要内的绝对路径和运行目录用于标识历史证据，不代表这些原始文件随 PR 交付。

## 覆盖范围

DAG 已从旧 ref 支持的 13 个节点恢复为规范模式的 68 个节点、164 个 observable、2 条前置边，全部为 delta。150 条来源义务中，140 条映射合同，2 条外部 catalogue 义务待解析，3 条为实现选择，5 条为作者约束。没有通过删除失败要求制造 reference gap。

| 评测状态 | 合同数 | 权重 | 本次结果 |
| --- | ---: | ---: | --- |
| active（完整计分） | 37 | 76 | 26 PASS、11 FAIL |
| partial（部分观测，不计主分） | 19 | 43 | 已执行检查：17 PASS、2 FAIL |
| deferred（尚无充分测量） | 12 | 29 | 未验证 |
| 合计 | 68 | 148 | 不等于完整要求通过 |

42 个案例包含 429 条业务断言，另有 3 条构建、启动、HTTP 可达性控制。报告中的 `requirement coverage: 68/68` 表示合同清单完整；不能用它代替 evaluator 覆盖率。首个独立 FND 快照没有显式 predecessor，Regression Score 为 N/A。

## 可复现入口

在本目录运行：

```bash
bash ./run.sh --validate-only
bash ./run.sh ../ref-answer/customer-system
bash ./run.sh --release
python3 ./calibration.py --evaluation . --output ./evidence/local-calibration.json
```

`--release` 必须实际运行 B 和 ref；保留 ref active 全通过、partial 已执行检查通过、B 可运行且有直接 delta 失败等严格门槛。ref 不通过时不能宣称发布校准通过。

运行依赖 Bash、Docker/Compose、curl、jq、Ruby；局部校准另需 Python 3。只读数据库测量使用 PostgreSQL 容器中的 psql/readlink；不要求候选提供参考实现的表名或额外测试 API。允许合法 trust 配置，必要时在内存中验证角色密码 verifier；无法测量的 verifier 明确报告 UNSUPPORTED，不当作实现失败。

## 本次修正

- 恢复规范 DAG 和完整合同投影，并明确绑定 work-order 的实际 SHA-256。
- 修复 Prometheus 文本格式、合法空白/尾逗号、路径标签解析和原有正则转义的误判；保留逐方法请求计数要求。
- 健康响应检查使用真实注入镜像的构建标识；监听地址测试明确覆盖容器环境和映射端口。
- 语言偏好通过隔离 Cookie jar 保留真实会话及附加 Cookie，接受合法带引号语言值；默认语言使用无偏好的请求。
- 将普通日志检查放在相关请求之后，覆盖 metrics 和错误流量。
- 增加实际 PostgreSQL database/user/credential/data_directory 观测，补齐两个原 partial 合同；不把数据库元数据当作产品持久化或迁移证明。
- 保留旧 evidence 和同级 code-eval 历史文件；本次校准记录集中在 `evidence/pr3-calibration-20260921/`。

## ref 的实际失败

| 失败类别 | 证据与要求 |
| --- | --- |
| Compose 输入传递 | `docker-compose.yml` 固定 BUILD_VERSION 和 HTTP_ADDR，没有传递 supplied 值。 |
| 配置诊断与完成日志 | `main.go` 使用默认 slog 文本输出，未提供要求的 JSON 日志；请求与日志关联检查也因此失败。 |
| 请求计数 | metrics 始终把累计请求标为当前 metrics 请求的 method/path，实际 POST 对应的 counter 没有增加。 |
| 会话语言偏好 | `selectLanguage` 只读 query/locale，不读成功 PATCH 后的语言 Cookie。 |
| 词汇响应 | 返回字符串数组，缺少每项 value、状态 label/label_language 等要求字段。 |
| 语言校验错误 | 422 错误没有要求的 `errors[{field,code}]`。 |

partial 另检出空 HTTP_METRICS_NAME 被默认填补而未拒绝；配置诊断缺少可验证的 JSON 对象，因此其诊断保密性检查也未通过。后者不是已证明泄露秘密，而是缺少要求格式下的证据。

ref 的 `WORK-ORDER-COVERAGE.md` 中 PASS 自述不等于本 evaluator 的实测结论。`DELIVERY-NOTES.md` 的 `node ../evaluation/run-api.mjs` 还指向该独立 ref 交付树中不存在的文件；现有声明检查未证明其可执行性，相关合同仍为 partial。

## Pipeline 资格限制

当前结果不能进入已完成校准的最终 benchmark：ref Positive Validation 失败，31 个合同仍为 partial/deferred；产品记录持久化、迁移完整性、初始化健康门控、在途请求宽限、网络出口等还没有完整测量。新增 SQL 检查仅观察元数据，没有产品记录快照/创建读取 oracle。

12.6、12.13 的精确 catalogue 文本仍需独立规范来源。PR3 附带的 catalogue 只有 ready 消息，不能据此编造 help/status 期望文本或声称完整验证翻译 fallback。

局部校准使用真实 matcher/runner HTTP 函数；它是针对测量边界的测试，不是浏览器 E2E，也不等于完整 ref 通过。完整等价 JSON 编码变体与 ref 的 68 个合同状态及 432 个断言/控制状态一致。

本次使用独立 Docker 项目和全新数据库卷。实际基础镜像摘要保留在构建证据中；ref 的 Dockerfile/Compose 仍使用可变标签，未改动上游交付物，因此跨时间固定镜像的最终 Stability Validation 仍有边界。

## 本次实测证据

| 运行 | 主分数 | 业务断言 PASS / FAIL | 结论 |
| --- | ---: | ---: | --- |
| 最新 ref 独立运行 | 71.05 | 345 / 84 | CANDIDATE_FAIL |
| release 内 ref 重跑 | 71.05 | 345 / 84 | 与独立运行逐项一致 |
| B 对照 | 23.68 | 82 / 347 | 30 个 active 合同直接失败 |
| 等价 JSON 编码实现 | 71.05 | 345 / 84 | 与 ref 的全部测量状态一致 |
| 删除 metrics 鉴权 | 67.11 | 342 / 87 | 新增 3 条鉴权失败 |
| 重启覆盖已有 help | 71.05 | 329 / 100 | 新增 16 条快照失败；目标为 partial，故主分不变 |

[本次综合判定 JSON](evidence/pr3-calibration-20260921/assessment.json) 汇总 ref 独立运行和 B/ref 发布校验；[运行清单](evidence/pr3-calibration-20260921/run-inventory.json) 记录本地原始报告的位置。

`--release` 实际退出码为 40（RELEASE_FAIL），原因是 ref Positive Validation 失败。B 的 30 个直接失败是有效的原始对照证据；整个发布校准仍不合格。两次 ref 的 68 个合同状态和 432 个断言/控制状态完全一致，所有 Docker 运行清理返回 0。

[局部 evaluator 校准](evidence/pr3-calibration-20260921/local-calibration.json) **63/63 PASS**：包括实际 matcher 边界、两种合法会话实现、忽略会话 mutant，以及 MD5/SCRAM 凭据验证边界。`calibration.py` 可独立复跑；具体变体修改记录在 [variants.json](evidence/pr3-calibration-20260921/variants.json)。

运行完成后仅修正报告的四处 executable 计数/权重字段和两处 SQL 覆盖说明，没有改变 cases 字节、合同语义、权重或 release 门槛。修正后的可执行计分合同为 37、权重为 76。历史报告不重写，其中旧 executable 字段仍可能显示完整清单 68；[聚合离线回归](evidence/pr3-calibration-20260921/aggregation-regression.json) 使用实际 runner 程序重放真实证据，确认逐合同结果和分数完全不变。测量时及最终配置分别保存在本地校准目录的 `runtime-configuration/`、`configuration/`（未纳入本 PR），此统计修正没有额外重跑 Docker。

DAG audit、投影检查、evaluator finalize/validate 均通过。历史旧 ref 的 100 分记录仍保留在 evidence 中，但不适用于本次 PR3 ref。
