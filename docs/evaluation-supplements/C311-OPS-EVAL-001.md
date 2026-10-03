# C311-OPS-EVAL-001：09–10 原生 case 补充索引

本索引补充测试观察程序，不修改 workorder。具体 case 关联不是完整 annex 语义闭包。`bundle.json` 保存精确 source、case、assertion 反向索引；下表列出额外边界解释。

| 索引 | 补充文件/定位 | DAG source-obligation | case | 判断方式/期望 | 类型 |
| --- | --- | --- | --- | --- | --- |
| C311-OPS-EVAL-001-B01 | C311-REF-C311/R/work-order.md 3.1、2.6、2.7、2.9 | 09_C311-CUMULATIVE#对应locator | late-09_c311-cumulative-service-request | 201/SUBMITTED；等价 replay 200 且完整业务 ID/representation 不变；缺 summary 422，旧记录仍可读且不变 | 规范解释和观察程序 |
| C311-OPS-EVAL-001-B02 | C311-REF-C311/R/work-order.md 3.2、3.4、3.5 | 09_C311-CUMULATIVE#对应locator | late-09_c311-cumulative-accepted-surfaces | concrete fixture ID 在 accepted Compose/workflow/report surface 可读；HTTP200 不能单独证明 | 观察程序 |
| C311-OPS-EVAL-001-B03 | C311-REF-C311/R/work-order.md 4.3、4.3(a)–(e) | 09_C311-CUMULATIVE#对应locator | late-09_c311-cumulative-callback | 无效签名/陈旧版本无改变；重复事件只有一个业务和 audit effect | 规范解释和观察程序 |
| C311-OPS-EVAL-001-B04 | C311-REF-C311/R/work-order.md 4.1、4.2、4.4、4.5 | 09_C311-CUMULATIVE#对应locator | late-09_c311-cumulative-external-observation | 真实产品 initiating call、supplied fixture effect、durable counterpart 相互对应；每个 pinned named outcome 有控制请求 | 观察程序 |
| C311-OPS-EVAL-001-B05 | C311-REF-OPS/R/work-order.md 3.1–3.4 | 10_OPS-CUMULATIVE#对应locator | late-10_ops-cumulative-seed-migrate | 实际 provisioning/migration/restart 后 fixture public seed 和选定业务快照不变 | 观察程序 |
| C311-OPS-EVAL-001-B06 | C311-REF-OPS/R/work-order.md 3.5、3.7–3.10、3.12 | 10_OPS-CUMULATIVE#对应locator | late-10_ops-cumulative-backup | 实际 documented command；archive 成员字节 hash 匹配 backup 前 fixture；全量解压内容无 runtime-only canary；缺 store 非零且无 complete archive | 观察程序 |
| C311-OPS-EVAL-001-B07 | C311-REF-OPS/R/work-order.md 3.6、3.11、3.11(a)–(f)、3.13 | 10_OPS-CUMULATIVE#对应locator | late-10_ops-cumulative-restore | 恢复账号/业务/附件/audit/workflow/reminder/recovery/mapping；corrupt archive 非零且 health 非 ready | 观察程序 |
| C311-OPS-EVAL-001-B08 | C311-REF-OPS/R/work-order.md 3.14、3.15 | 10_OPS-CUMULATIVE#对应locator | late-10_ops-cumulative-dependency-outage | controlled outage 出现 sourced degraded response 且无秘密；finally 恢复 dependency，旧状态保持 | 观察程序 |

每个 assertion ID 为 `case ID + '.' + key`；精确键、期望和定位见以下逐断言表。对应执行 DAG 节点为 `LATE-` 加全大写 case ID，source-obligation 为 `source_task#locator`。没有新增默认可打分的业务规则。

## 输入与剩余边界

`LATE_C311_OPS_FIXTURE_JSON` 是 evaluator 固定、版本绑定的 fixture descriptor，不是候选提供的任意测试计划；运行证据需绑定该文件 SHA256。expected 来自 supplied runtime 或 backup 前独立观测，不可从待测结果反向填期望。descriptor 含 token 和秘密时不能写入普通证据。

创建需要 source-valid payload 和真实 scope token，不默认接受 `Bearer fixture`。callback 需要 valid external event、既有 request、audit observer、runtime secret。乱序场景目前仅覆盖较旧 external version，不证明所有状态迁移和 arrival-order 规则。HTTP401/409 是当前边界观察约定，workorder 没有固定这些 response code，需在后续独立审查中确认其 companion contract 依据；不可当成新增客户规则。完整 named outcomes 列表仍需独立核查。

backup/restore 仅在明示 evaluator-owned clean stores 上调用候选已文档化固定 argv。当前 adapter 为防止任意 shell，仅允许 candidate tree 内以 backup/restore 命名的 executable；这个命名限制属于 adapter 能力，不是客户实现限制，其他命名 BLOCKED，待补 reviewed adapter。tar/zip 可观察解压成员，其他 archive 格式 BLOCKED，不能作为产品失败。特定文件名、SQL 表名和存储布局不是新增客户规则。

Compose 控制只允许 context 明示 owned project；不删除 persistent volume。应用重启和 dependency 恢复后等待 ready。等待预算是 evaluator 停止条件，不是新增 SLA。所有缺失夹具逐断言 BLOCKED，保留覆盖分母；前置 create/restore 失败后的关系断言 BLOCKED，不能归因产品失败。

`C311-OPS-EVAL-001-B09`：corrupt-archive restore 必须使用独立的 `<owned-project>-restore-negative` 项目及不同应用端点，不能把正常产品运行环境损坏后留给后续 case。fixture 需声明 `negative_restore.base_url`、该独立项目的 `cleanup_argv`、`restore_invalid_target_project`，在 finally 清理；清理失败使对应断言 BLOCKED、证据无效。该条补充 workorder OPS 3.13，DAG `10_OPS-CUMULATIVE#3.13`，case `late-10_ops-cumulative-restore`，assertion `late-10_ops-cumulative-restore.failure`，属于测试隔离/恢复程序。

probe 保存 descriptor 执行前后 SHA256，若内容变化则本次所有断言 BLOCKED、receipt 无效；不保存 descriptor 秘密值。

## 验证状态

`test_probe.py` 已验证无 fixture 时全部 BLOCKED、case/scenario/assertion 唯一，以及本地 negative HTTP200 create mutant 触发 FAIL 而依赖 replay BLOCKED。完整 ref/B integration、backup/restore 校准尚未执行。

当前 09 reference 暴露 `/api/v1/civicworks/callback`，最新 annex 固定 `/integrations/civicworks/events`；case 使用后者，不修改契约迁就 reference。当前 10 reference 未观察到 backup/restore 命令。测试定义覆盖率不等于产品通过率。

## Exact assertion index

| Unique index | Source file | Source-obligation ID | DAG case node | Assertion | Expected |
| --- | --- | --- | --- | --- | --- |
| C311-OPS-EVAL-001-001 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#3.1 | LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST | late-09_c311-cumulative-service-request.create | Source-valid authenticated service request creates durable SUBMITTED record, retrievable through the shared API. |
| C311-OPS-EVAL-001-002 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#2.9 | LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST | late-09_c311-cumulative-service-request.replay | Equivalent replay retains business identifier and original response; no second request. |
| C311-OPS-EVAL-001-003 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#2.6 | LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST | late-09_c311-cumulative-service-request.invalid | Missing mandatory summary fails validation and cannot overwrite the committed request. |
| C311-OPS-EVAL-001-004 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#2.7 | LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST | late-09_c311-cumulative-service-request.invalid | Missing mandatory summary fails validation and cannot overwrite the committed request. |
| C311-OPS-EVAL-001-005 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#3.2 | LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES | late-09_c311-cumulative-accepted-surfaces.records | New service request is observable through the accepted Compose record surface, with source-case mapping. |
| C311-OPS-EVAL-001-006 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#3.4 | LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES | late-09_c311-cumulative-accepted-surfaces.workflow | City311 fixture workflow is inspectable through accepted workflow definition and execution surfaces. |
| C311-OPS-EVAL-001-007 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#3.5 | LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES | late-09_c311-cumulative-accepted-surfaces.report | City311 fixture report is inspectable through accepted report catalogue and builder surfaces. |
| C311-OPS-EVAL-001-008 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3 | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.signature | Invalid signature leaves request status/version unchanged. |
| C311-OPS-EVAL-001-009 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3(a) | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.signature | Invalid signature leaves request status/version unchanged. |
| C311-OPS-EVAL-001-010 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3(b) | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.version | Stale external version cannot mutate committed request. |
| C311-OPS-EVAL-001-011 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3(c) | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.order | Out-of-order event is rejected without changing current committed state. |
| C311-OPS-EVAL-001-012 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3(d) | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.replay | Valid duplicate event is acknowledged without duplicate transition or side effects. |
| C311-OPS-EVAL-001-013 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.3(e) | LATE-LATE-09_C311-CUMULATIVE-CALLBACK | late-09_c311-cumulative-callback.replay | Valid duplicate event is acknowledged without duplicate transition or side effects. |
| C311-OPS-EVAL-001-014 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.1 | LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION | late-09_c311-cumulative-external-observation.mapping | Initiating mapping request appears only in supplied mapping fixture observation. |
| C311-OPS-EVAL-001-015 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.2 | LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION | late-09_c311-cumulative-external-observation.civicworks | Assignment creates one order in supplied work-order fixture with business mapping. |
| C311-OPS-EVAL-001-016 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.4 | LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION | late-09_c311-cumulative-external-observation.mail | Accepted durable mail record and supplied SMTP observation agree on one delivery. |
| C311-OPS-EVAL-001-017 | specification-first/episodes/C311-REF-C311/R/work-order.md | 09_C311-CUMULATIVE#4.5 | LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION | late-09_c311-cumulative-external-observation.outcomes | Each named external outcome has an executable candidate-usable fixture-control request. |
| C311-OPS-EVAL-001-018 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.1 | LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE | late-10_ops-cumulative-seed-migrate.seed | Clean launch public seed entities/IDs match pinned fixture; provisioning replay produces no duplicate. |
| C311-OPS-EVAL-001-019 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.2 | LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE | late-10_ops-cumulative-seed-migrate.seed | Clean launch public seed entities/IDs match pinned fixture; provisioning replay produces no duplicate. |
| C311-OPS-EVAL-001-020 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.3 | LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE | late-10_ops-cumulative-seed-migrate.migration | Documented repeatable migration preserves IDs and committed visible records. |
| C311-OPS-EVAL-001-021 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.4 | LATE-LATE-10_OPS-CUMULATIVE-SEED-MIGRATE | late-10_ops-cumulative-seed-migrate.restart | Application-only restart with retained declared stores preserves visible committed state. |
| C311-OPS-EVAL-001-022 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.5 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.command | Documented backup command executes non-interactively and exits zero for ready declared stores. |
| C311-OPS-EVAL-001-023 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.7 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.postgres | Completed archive contains PostgreSQL dump bytes required by fixture-backed restored product. |
| C311-OPS-EVAL-001-024 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.8 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.attachments | Completed archive contains fixture attachment bytes and metadata. |
| C311-OPS-EVAL-001-025 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.9 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.recovery | Completed archive contains queued recovery records and integration mappings. |
| C311-OPS-EVAL-001-026 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.10 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.secrets | Completed archive omits runtime-only secret canaries. |
| C311-OPS-EVAL-001-027 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.12 | LATE-LATE-10_OPS-CUMULATIVE-BACKUP | late-10_ops-cumulative-backup.failure | Missing-store backup exits nonzero and does not produce a complete archive. |
| C311-OPS-EVAL-001-028 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.6 | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.command | Documented restore executes non-interactively into clean isolated declared stores. |
| C311-OPS-EVAL-001-029 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11 | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.accounts | Restore preserves accepted account identifiers and usable authentication. |
| C311-OPS-EVAL-001-030 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(a) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.accounts | Restore preserves accepted account identifiers and usable authentication. |
| C311-OPS-EVAL-001-031 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(b) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.records | Restore preserves business IDs and values. |
| C311-OPS-EVAL-001-032 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(c) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.attachments | Authorized restored attachment download matches original bytes and metadata. |
| C311-OPS-EVAL-001-033 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(d) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.audit | Restored audit entry IDs and facts match backup state. |
| C311-OPS-EVAL-001-034 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(e) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.workflows | Restored workflows/reminders retain definitions and lifecycle state. |
| C311-OPS-EVAL-001-035 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.11(f) | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.recovery | Restored queued recovery state and integration mappings retain their relationships. |
| C311-OPS-EVAL-001-036 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.13 | LATE-LATE-10_OPS-CUMULATIVE-RESTORE | late-10_ops-cumulative-restore.failure | Corrupt-archive restore exits nonzero and ready health remains unavailable. |
| C311-OPS-EVAL-001-037 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.14 | LATE-LATE-10_OPS-CUMULATIVE-DEPENDENCY-OUTAGE | late-10_ops-cumulative-dependency-outage.degraded | Controlled required dependency outage exposes sourced degraded response without runtime-secret disclosure. |
| C311-OPS-EVAL-001-038 | specification-first/episodes/C311-REF-OPS/R/work-order.md | 10_OPS-CUMULATIVE#3.15 | LATE-LATE-10_OPS-CUMULATIVE-DEPENDENCY-OUTAGE | late-10_ops-cumulative-dependency-outage.recovery | Restoring dependency restores operation and preserves accepted business state. |
