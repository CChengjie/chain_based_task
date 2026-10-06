# OPS-CUMULATIVE 累计验收包

`B/customer-system` 是冻结的 `09_C311-CUMULATIVE/ref-answer/customer-system` 字节副本；`ref-answer/customer-system` 在这个累计产品上增加 OPS 运行、备份与恢复能力。它继承 FND、SYS、DATA、CMP、AUT、FED、RPT、WEB 和 City311。来源树与继承关系记录在 `../lineage/ref-b-lineage.json`；产品通过率须读取对应版本的实际运行证据。

## 单一评测入口

从本节点目录运行：

```bash
bash evaluation/run.sh --validate-only
bash evaluation/run.sh --candidate ref-answer/customer-system
```

评测配置在 `evaluation/config/`，执行代码在 `evaluation/runtime/`，夹具在 `evaluation/fixtures/`，覆盖与审查清单在 `evaluation/review/`，运行证据在 `evaluation/evidence/`。`R/work-order.md` 和 `R/contract-dag.yaml` 分别记录 workorder 快照与累计合同 DAG。旧专项脚本与报告保存在 `evaluation/history/legacy-before-workorder-pipeline/`，不作为新版本的通过证明。

显式选择 case 的诊断结果只代表所选观察范围。最终同版完整ref为**3616/3640＝99.34%**，新增OPS为**24/24＝100%**，B旧scope为3590/3616＝99.28%；定义覆盖率、适用断言通过率、全部声明断言通过率与加权 DAG 分数分别报告。缺失夹具、未执行项和失败项必须保留。ref仍为CANDIDATE_FAIL/退出10，保留6FAIL与18SKIP；B旧scope诊断保留8FAIL与18SKIP，新增24项NOT_EVALUATED。两次cleanup=0，lineagev23已核对全部9组继承关系。详细结果见 [OPS最终报告](../../docs/evaluation-supplements/OPS-REPAIR-FULL-RESULT-20261005.md)。

## 产品运行与运维命令

完整配置和启动步骤见 `ref-answer/customer-system/DELIVERY-NOTES.md`。应用启动自动执行 PostgreSQL 迁移与幂等种子初始化；当前没有单独的 `seed` 或 `migrate` 子命令。应用容器、PostgreSQL、数据与附件卷沿用交付的 `docker-compose.yml`。

从 `ref-answer/customer-system` 运行真实运维命令：

```bash
./backup ARCHIVE --compose-file COMPOSE_FILE --compose-project PROJECT --compose-env-file RUNTIME_ENV
./restore ARCHIVE --compose-file COMPOSE_FILE --compose-project PROJECT --compose-env-file RUNTIME_ENV
python3 verification/test_ops_archive.py
```

需要 Python 3、本地 Docker Compose 及明确命名的项目。`OPS_COMPOSE_FILE`、`OPS_COMPOSE_PROJECT`、`OPS_COMPOSE_ENV_FILE` 可代替同名参数。备份暂停应用，保存真实 PostgreSQL 自定义格式转储、附件字节、恢复关系快照和完整性清单，再启动应用。恢复先验证归档，仅接受空数据库及空附件卷；失败时不能宣称应用已经恢复就绪。归档是敏感操作产物，交付程序使用 0600 权限。

原始运行历史和前节点证据保留；完整 workorder/annex 语义认证、跨主机恢复和中途恢复失败的编排不由这些局部检查自动证明。
