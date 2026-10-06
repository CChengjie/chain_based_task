# AUT 本轮 case 与补充边界清单

本文件由 `tools/coverage90/aut/build_cases.py` 生成，记录本轮编写的测试与来源。执行结果以版本绑定的 runner 报告为准。存在测试关联不表示本条全部断言已经验证；这里不声明任何条款的完整语义闭包。

本轮新增 165 个 case，668 条来源断言；新 case 加旧 case 精确复用关联 424 个主 workorder 定位点。公共继承映射由共享整合工具另行计算。

完整期望值和 Contract 判断方式见 `tools/coverage90/aut/bindings.json`；补充边界索引见 `docs/evaluation-supplements/AUT-EVAL-002.md`。

| workorder 定位点 | DAG obligation | 本轮/既有直接 case | 编写状态 |
|---|---|---|---|
| 1.1 | 05_AUT-CUMULATIVE#1.1 | 无 | needs_specific_case |
| 1.2 | 05_AUT-CUMULATIVE#1.2 | 无 | needs_specific_case |
| 1.3 | 05_AUT-CUMULATIVE#1.3 | 无 | execution_frame_or_context_review |
| 2.1 | 05_AUT-CUMULATIVE#2.1 | 无 | needs_specific_case |
| 2.2 | 05_AUT-CUMULATIVE#2.2 | 无 | needs_specific_case |
| 2.3 | 05_AUT-CUMULATIVE#2.3 | core-baseline-health | case_authored |
| 2.4 | 05_AUT-CUMULATIVE#2.4 | 无 | needs_specific_case |
| 2.5 | 05_AUT-CUMULATIVE#2.5 | base-healthy-secrecy | case_authored |
| 2.6 | 05_AUT-CUMULATIVE#2.6 | cov90-aut-database-recovery | case_authored |
| 2.7 | 05_AUT-CUMULATIVE#2.7 | base-api-errors | case_authored |
| 2.8 | 05_AUT-CUMULATIVE#2.8 | 无 | needs_specific_case |
| 2.9 | 05_AUT-CUMULATIVE#2.9 | 无 | needs_specific_case |
| 2.9(a) | 05_AUT-CUMULATIVE#2.9(a) | 无 | needs_specific_case |
| 2.9(b) | 05_AUT-CUMULATIVE#2.9(b) | 无 | needs_specific_case |
| 2.10 | 05_AUT-CUMULATIVE#2.10 | 无 | needs_specific_case |
| 2.11 | 05_AUT-CUMULATIVE#2.11 | 无 | needs_specific_case |
| 2.12 | 05_AUT-CUMULATIVE#2.12 | base-invalid-http_addr | case_authored |
| 2.13 | 05_AUT-CUMULATIVE#2.13 | base-api-errors | case_authored |
| 2.13(a) | 05_AUT-CUMULATIVE#2.13(a) | base-api-errors | case_authored |
| 2.13(b) | 05_AUT-CUMULATIVE#2.13(b) | 无 | needs_specific_case |
| 2.13(c) | 05_AUT-CUMULATIVE#2.13(c) | 无 | needs_specific_case |
| 2.13(d) | 05_AUT-CUMULATIVE#2.13(d) | 无 | needs_specific_case |
| 2.14 | 05_AUT-CUMULATIVE#2.14 | base-api-errors | case_authored |
| 2.15 | 05_AUT-CUMULATIVE#2.15 | 无 | needs_specific_case |
| 2.16 | 05_AUT-CUMULATIVE#2.16 | cov90-aut-unauthorized-get-event-types, cov90-aut-unauthorized-get-workflow-executions, cov90-aut-unauthorized-get-workflows, cov90-aut-unauthorized-post-workflows | case_authored |
| 2.17 | 05_AUT-CUMULATIVE#2.17 | aut-expanded-anonymous-role-grant, aut-expanded-unauthenticated-get-automation, aut-expanded-unauthenticated-get-event-types, aut-expanded-unauthenticated-get-missing-execution, aut-expanded-unauthenticated-get-missing-workflow, aut-expanded-unauthenticated-get-workflow-executions, aut-expanded-unauthenticated-get-workflows, aut-expanded-unauthenticated-patch-missing-workflow, aut-expanded-unauthenticated-post-activate, aut-expanded-unauthenticated-post-deactivate, aut-expanded-unauthenticated-post-test, aut-expanded-unauthenticated-post-workflows | existing_direct_case |
| 2.18 | 05_AUT-CUMULATIVE#2.18 | cov90-aut-denied-write-no-change, cov90-aut-designer-foreign-workflow, cov90-aut-unauthorized-get-event-types, cov90-aut-unauthorized-get-workflow-executions, cov90-aut-unauthorized-get-workflows, cov90-aut-unauthorized-post-workflows | case_authored |
| 2.19 | 05_AUT-CUMULATIVE#2.19 | cov90-aut-denied-write-no-change | case_authored |
| 2.20 | 05_AUT-CUMULATIVE#2.20 | 无 | needs_specific_case |
| 2.21 | 05_AUT-CUMULATIVE#2.21 | 无 | needs_specific_case |
| 2.22 | 05_AUT-CUMULATIVE#2.22 | cov90-aut-failed-record-transaction | case_authored |
| 2.23 | 05_AUT-CUMULATIVE#2.23 | cov90-aut-failed-record-transaction | case_authored |
| 2.24 | 05_AUT-CUMULATIVE#2.24 | 无 | needs_specific_case |
| 2.25 | 05_AUT-CUMULATIVE#2.25 | 无 | needs_specific_case |
| 2.26 | 05_AUT-CUMULATIVE#2.26 | 无 | needs_specific_case |
| 2.27 | 05_AUT-CUMULATIVE#2.27 | 无 | needs_specific_case |
| 3.1 | 05_AUT-CUMULATIVE#3.1 | aut-workflow-startup-inputs | case_authored |
| 3.1[WORKFLOW_OAUTH_TOKEN_URL] | 05_AUT-CUMULATIVE#3.1[WORKFLOW_OAUTH_TOKEN_URL] | aut-workflow-startup-inputs | case_authored |
| 3.1[WORKFLOW_API_BASE_URL] | 05_AUT-CUMULATIVE#3.1[WORKFLOW_API_BASE_URL] | aut-workflow-startup-inputs | case_authored |
| 3.1[WORKFLOW_CLIENT_ID] | 05_AUT-CUMULATIVE#3.1[WORKFLOW_CLIENT_ID] | aut-workflow-startup-inputs | case_authored |
| 3.1[WORKFLOW_CLIENT_SECRET] | 05_AUT-CUMULATIVE#3.1[WORKFLOW_CLIENT_SECRET] | aut-workflow-startup-inputs | case_authored |
| 3.1[SCHEDULER_TICK_SECONDS] | 05_AUT-CUMULATIVE#3.1[SCHEDULER_TICK_SECONDS] | aut-workflow-startup-inputs | case_authored |
| 3.1[BENCHMARK_NOW] | 05_AUT-CUMULATIVE#3.1[BENCHMARK_NOW] | aut-workflow-startup-inputs | case_authored |
| 3.2 | 05_AUT-CUMULATIVE#3.2 | aut-workflow-startup-inputs | case_authored |
| 3.3 | 05_AUT-CUMULATIVE#3.3 | aut-workflow-startup-inputs | case_authored |
| 3.4 | 05_AUT-CUMULATIVE#3.4 | aut-target-health-resilience | case_authored |
| 3.5 | 05_AUT-CUMULATIVE#3.5 | aut-target-health-resilience | case_authored |
| 3.6 | 05_AUT-CUMULATIVE#3.6 | cov90-aut-http-redirect | case_authored |
| 4.1 | 05_AUT-CUMULATIVE#4.1 | cov90-aut-event-catalog-exact | case_authored |
| 4.2 | 05_AUT-CUMULATIVE#4.2 | aut-expanded-invalid-trigger-type, cov90-aut-event-catalog-exact | case_authored |
| 4.3 | 05_AUT-CUMULATIVE#4.3 | aut-expanded-record-trigger-missing-scope | existing_direct_case |
| 4.4 | 05_AUT-CUMULATIVE#4.4 | cov90-aut-record-trigger-model | case_authored |
| 4.4(a) | 05_AUT-CUMULATIVE#4.4(a) | cov90-aut-record-trigger-model | case_authored |
| 4.4(b) | 05_AUT-CUMULATIVE#4.4(b) | cov90-aut-record-trigger-model | case_authored |
| 4.5 | 05_AUT-CUMULATIVE#4.5 | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.6 | 05_AUT-CUMULATIVE#4.6 | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.6(a) | 05_AUT-CUMULATIVE#4.6(a) | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.6(b) | 05_AUT-CUMULATIVE#4.6(b) | cov90-aut-authority95-deletion-denied | case_authored |
| 4.6(c) | 05_AUT-CUMULATIVE#4.6(c) | cov90-aut-authority95-deletion-denied | case_authored |
| 4.6(d) | 05_AUT-CUMULATIVE#4.6(d) | cov90-aut-authority95-deletion-denied | case_authored |
| 4.7 | 05_AUT-CUMULATIVE#4.7 | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.7(a) | 05_AUT-CUMULATIVE#4.7(a) | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.7(b) | 05_AUT-CUMULATIVE#4.7(b) | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.8 | 05_AUT-CUMULATIVE#4.8 | cov90-aut-enabled-gate | case_authored |
| 4.9 | 05_AUT-CUMULATIVE#4.9 | cov90-aut-unresolvable-module | case_authored |
| 4.9(a) | 05_AUT-CUMULATIVE#4.9(a) | cov90-aut-unresolvable-module | case_authored |
| 4.9(b) | 05_AUT-CUMULATIVE#4.9(b) | cov90-aut-unresolvable-module | case_authored |
| 4.10 | 05_AUT-CUMULATIVE#4.10 | cov90-aut-schedule-event-shape | case_authored |
| 4.10(a) | 05_AUT-CUMULATIVE#4.10(a) | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.10(b) | 05_AUT-CUMULATIVE#4.10(b) | cov90-aut-event-created, cov90-aut-event-updated | case_authored |
| 4.10(c) | 05_AUT-CUMULATIVE#4.10(c) | cov90-aut-event-deleted | case_authored |
| 4.10(d) | 05_AUT-CUMULATIVE#4.10(d) | cov90-aut-schedule-event-shape | case_authored |
| 4.11 | 05_AUT-CUMULATIVE#4.11 | aut-admin-workflow-lifecycle | case_authored |
| 4.11[trigger_id] | 05_AUT-CUMULATIVE#4.11[trigger_id] | cov90-aut-model-and-versioning | case_authored |
| 4.11[event_type] | 05_AUT-CUMULATIVE#4.11[event_type] | cov90-aut-model-and-versioning, cov90-aut-record-trigger-model | case_authored |
| 4.11[namespace] | 05_AUT-CUMULATIVE#4.11[namespace] | cov90-aut-model-and-versioning, cov90-aut-record-trigger-model | case_authored |
| 4.11[module] | 05_AUT-CUMULATIVE#4.11[module] | cov90-aut-model-and-versioning, cov90-aut-record-trigger-model | case_authored |
| 4.11[enabled] | 05_AUT-CUMULATIVE#4.11[enabled] | cov90-aut-model-and-versioning | case_authored |
| 4.11[schedule] | 05_AUT-CUMULATIVE#4.11[schedule] | aut-expanded-missing-schedule, cov90-aut-model-and-versioning | case_authored |
| 4.12 | 05_AUT-CUMULATIVE#4.12 | cov90-aut-enabled-gate | case_authored |
| 4.12(a) | 05_AUT-CUMULATIVE#4.12(a) | cov90-aut-enabled-gate | case_authored |
| 4.12(b) | 05_AUT-CUMULATIVE#4.12(b) | cov90-aut-enabled-gate | case_authored |
| 4.13 | 05_AUT-CUMULATIVE#4.13 | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 4.14 | 05_AUT-CUMULATIVE#4.14 | cov90-aut-record-trigger-model | case_authored |
| 4.15 | 05_AUT-CUMULATIVE#4.15 | cov90-aut-failed-record-transaction | case_authored |
| 4.15(a) | 05_AUT-CUMULATIVE#4.15(a) | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated, cov90-aut-failed-record-transaction | case_authored |
| 4.15(b) | 05_AUT-CUMULATIVE#4.15(b) | cov90-aut-failed-record-transaction | case_authored |
| 4.16 | 05_AUT-CUMULATIVE#4.16 | cov90-aut-unresolvable-module | case_authored |
| 5.1 | 05_AUT-CUMULATIVE#5.1 | aut-admin-workflow-lifecycle | case_authored |
| 5.2 | 05_AUT-CUMULATIVE#5.2 | aut-expanded-duplicate-handle, cov90-aut-reject-duplicate-code | case_authored |
| 5.3 | 05_AUT-CUMULATIVE#5.3 | cov90-aut-model-and-versioning | case_authored |
| 5.4 | 05_AUT-CUMULATIVE#5.4 | aut-expanded-condition-missing-left, aut-expanded-condition-missing-right, cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3 | case_authored |
| 5.5 | 05_AUT-CUMULATIVE#5.5 | aut-expanded-condition-invalid-operator, cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3 | case_authored |
| 5.6 | 05_AUT-CUMULATIVE#5.6 | aut-engine-skipped-history, cov90-aut-live-skipped | case_authored |
| 5.7 | 05_AUT-CUMULATIVE#5.7 | cov90-aut-model-and-versioning | case_authored |
| 5.8 | 05_AUT-CUMULATIVE#5.8 | aut-expanded-patch-missing-if-match, aut-expanded-patch-stale-if-match | existing_direct_case |
| 5.9 | 05_AUT-CUMULATIVE#5.9 | cov90-aut-audit95-boundary | case_authored |
| 5.10 | 05_AUT-CUMULATIVE#5.10 | cov90-aut-model-and-versioning | case_authored |
| 5.11 | 05_AUT-CUMULATIVE#5.11 | cov90-aut-designer-other-run-as, cov90-aut-run-as-recheck | case_authored |
| 5.12 | 05_AUT-CUMULATIVE#5.12 | aut-expanded-unknown-run-as, cov90-aut-designer-other-run-as, cov90-aut-run-as-recheck | case_authored |
| 5.13 | 05_AUT-CUMULATIVE#5.13 | aut-admin-workflow-lifecycle | case_authored |
| 5.13[workflow_id] | 05_AUT-CUMULATIVE#5.13[workflow_id] | cov90-aut-model-and-versioning | case_authored |
| 5.13[handle] | 05_AUT-CUMULATIVE#5.13[handle] | aut-expanded-handle-empty, aut-expanded-handle-length-65, aut-expanded-handle-space, aut-expanded-handle-unicode, aut-expanded-handle-upper, cov90-aut-handle-bound-1, cov90-aut-handle-bound-64, cov90-aut-model-and-versioning | case_authored |
| 5.13[name] | 05_AUT-CUMULATIVE#5.13[name] | aut-expanded-name-too-long, cov90-aut-model-and-versioning, cov90-aut-name-bound-1, cov90-aut-name-bound-120, cov90-aut-reject-long-name-code, cov90-aut-reject-name-empty | case_authored |
| 5.13[trigger] | 05_AUT-CUMULATIVE#5.13[trigger] | cov90-aut-model-and-versioning | case_authored |
| 5.13[active] | 05_AUT-CUMULATIVE#5.13[active] | cov90-aut-model-and-versioning | case_authored |
| 5.13[active_version] | 05_AUT-CUMULATIVE#5.13[active_version] | cov90-aut-model-and-versioning | case_authored |
| 5.13[conditions] | 05_AUT-CUMULATIVE#5.13[conditions] | aut-expanded-conditions-too-many, cov90-aut-model-and-versioning, cov90-aut-reject-too-many-conditions-code | case_authored |
| 5.13[actions] | 05_AUT-CUMULATIVE#5.13[actions] | aut-expanded-actions-empty, aut-expanded-actions-too-many, cov90-aut-model-and-versioning | case_authored |
| 5.13[run_as] | 05_AUT-CUMULATIVE#5.13[run_as] | cov90-aut-model-and-versioning | case_authored |
| 5.13[version] | 05_AUT-CUMULATIVE#5.13[version] | cov90-aut-model-and-versioning | case_authored |
| 5.13[trigger_status] | 05_AUT-CUMULATIVE#5.13[trigger_status] | cov90-aut-model-and-versioning | case_authored |
| 5.13[created_by, updated_by] | 05_AUT-CUMULATIVE#5.13[created_by, updated_by] | cov90-aut-model-and-versioning | case_authored |
| 5.13[created_at, updated_at] | 05_AUT-CUMULATIVE#5.13[created_at, updated_at] | cov90-aut-model-and-versioning | case_authored |
| 5.14 | 05_AUT-CUMULATIVE#5.14 | aut-expanded-in-21-array, aut-expanded-in-empty-array, aut-expanded-is-set-with-right, cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3 | case_authored |
| 5.15 | 05_AUT-CUMULATIVE#5.15 | cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3 | case_authored |
| 5.15[EQ] | 05_AUT-CUMULATIVE#5.15[EQ] | aut-expanded-condition-eq-false, aut-expanded-condition-eq-true, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1 | case_authored |
| 5.15[NEQ] | 05_AUT-CUMULATIVE#5.15[NEQ] | aut-expanded-condition-neq-false, aut-expanded-condition-neq-true, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3 | case_authored |
| 5.15[LT] | 05_AUT-CUMULATIVE#5.15[LT] | aut-expanded-condition-lt-false, aut-expanded-condition-lt-true, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5 | case_authored |
| 5.15[LTE] | 05_AUT-CUMULATIVE#5.15[LTE] | aut-expanded-condition-lte-false, aut-expanded-condition-lte-true, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7 | case_authored |
| 5.15[GT] | 05_AUT-CUMULATIVE#5.15[GT] | aut-expanded-condition-gt-false, aut-expanded-condition-gt-true, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9 | case_authored |
| 5.15[GTE] | 05_AUT-CUMULATIVE#5.15[GTE] | aut-expanded-condition-gte-false, aut-expanded-condition-gte-true, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11 | case_authored |
| 5.15[IN] | 05_AUT-CUMULATIVE#5.15[IN] | aut-expanded-condition-in-false, aut-expanded-condition-in-true, cov90-aut-condition-in-18, cov90-aut-condition-in-19 | case_authored |
| 5.15[CONTAINS] | 05_AUT-CUMULATIVE#5.15[CONTAINS] | aut-expanded-condition-contains-false, aut-expanded-condition-contains-true, cov90-aut-condition-contains-12, cov90-aut-condition-contains-13 | case_authored |
| 5.15[IS_SET] | 05_AUT-CUMULATIVE#5.15[IS_SET] | aut-expanded-condition-is_set-false, aut-expanded-condition-is_set-true, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15 | case_authored |
| 5.15[IS_NOT_SET] | 05_AUT-CUMULATIVE#5.15[IS_NOT_SET] | aut-expanded-condition-is_not_set-false, aut-expanded-condition-is_not_set-true, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17 | case_authored |
| 5.16 | 05_AUT-CUMULATIVE#5.16 | cov90-aut-condition95-null-failure | case_authored |
| 5.17 | 05_AUT-CUMULATIVE#5.17 | aut-admin-workflow-lifecycle | case_authored |
| 5.17(a) | 05_AUT-CUMULATIVE#5.17(a) | aut-engine-refused-firing, aut-engine-skipped-firing, cov90-aut-action-assign, cov90-aut-action-create-record, cov90-aut-action-http-call, cov90-aut-action-send-mail, cov90-aut-action-set-field, cov90-aut-audit95-boundary, cov90-aut-authority95-action-denied, cov90-aut-authority95-deletion-denied, cov90-aut-clock-observation, cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3, cov90-aut-condition95-null-failure, cov90-aut-create-null-runtime, cov90-aut-cycle-activation, cov90-aut-cycle-enablement, cov90-aut-designer-own-schedule-history, cov90-aut-effect-assign, cov90-aut-effect-set_field, cov90-aut-enabled-gate, cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated, cov90-aut-expression-type-boolean, cov90-aut-expression-type-null, cov90-aut-expression-type-number, cov90-aut-expression-type-string, cov90-aut-failed-record-transaction, cov90-aut-future-under-benchmark, cov90-aut-handle-bound-1, cov90-aut-handle-bound-64, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-inflight-interrupt, cov90-aut-inflight-version-and-deactivate, cov90-aut-live-create-record, cov90-aut-live-skipped, cov90-aut-missing-actions, cov90-aut-missing-handle, cov90-aut-missing-name, cov90-aut-missing-run_as, cov90-aut-missing-trigger, cov90-aut-model-and-versioning, cov90-aut-name-bound-1, cov90-aut-name-bound-120, cov90-aut-oauth-expiry, cov90-aut-oauth-reuse, cov90-aut-oauth-revoked, cov90-aut-record-extra-member, cov90-aut-record-field-type, cov90-aut-record-trigger-model, cov90-aut-repeating-coalescing, cov90-aut-run-as-recheck, cov90-aut-schedule-event-shape, cov90-aut-second-designer-owned-workflow, cov90-aut-snapshot-test, cov90-aut-test-field-file, cov90-aut-test-field-inactive, cov90-aut-test-field-many, cov90-aut-test-field-unknown, cov90-aut-test-generated-actor, cov90-aut-test-generated-occurred_at, cov90-aut-test-generated-resource_type, cov90-aut-test-no-http-effect, cov90-aut-unresolvable-module, cov90-aut-wrong-change-kind | case_authored |
| 5.17(b) | 05_AUT-CUMULATIVE#5.17(b) | cov90-aut-model-and-versioning | case_authored |
| 5.17(c) | 05_AUT-CUMULATIVE#5.17(c) | aut-expanded-server-owned-active, aut-expanded-server-owned-active_version, aut-expanded-server-owned-created_at, aut-expanded-server-owned-created_by, aut-expanded-server-owned-trigger_status, aut-expanded-server-owned-updated_at, aut-expanded-server-owned-updated_by, aut-expanded-server-owned-version, aut-expanded-server-owned-workflow_id | existing_direct_case |
| 5.17(d) | 05_AUT-CUMULATIVE#5.17(d) | cov90-aut-reject-unexpected-member | case_authored |
| 5.18 | 05_AUT-CUMULATIVE#5.18 | cov90-aut-model-and-versioning | case_authored |
| 5.18(a) | 05_AUT-CUMULATIVE#5.18(a) | cov90-aut-model-and-versioning | case_authored |
| 5.18(b) | 05_AUT-CUMULATIVE#5.18(b) | cov90-aut-model-and-versioning | case_authored |
| 5.18(c) | 05_AUT-CUMULATIVE#5.18(c) | cov90-aut-model-and-versioning | case_authored |
| 5.19 | 05_AUT-CUMULATIVE#5.19 | cov90-aut-model-and-versioning | case_authored |
| 5.20 | 05_AUT-CUMULATIVE#5.20 | aut-admin-workflow-lifecycle | case_authored |
| 5.20(a) | 05_AUT-CUMULATIVE#5.20(a) | cov90-aut-inflight-version-and-deactivate, cov90-aut-model-and-versioning | case_authored |
| 5.20(b) | 05_AUT-CUMULATIVE#5.20(b) | cov90-aut-model-and-versioning | case_authored |
| 5.21 | 05_AUT-CUMULATIVE#5.21 | cov90-aut-run-as-recheck | case_authored |
| 5.21(a) | 05_AUT-CUMULATIVE#5.21(a) | cov90-aut-run-as-recheck | case_authored |
| 5.21(b) | 05_AUT-CUMULATIVE#5.21(b) | cov90-aut-run-as-recheck | case_authored |
| 6.1 | 05_AUT-CUMULATIVE#6.1 | cov90-aut-reject-assign-wrong-type, cov90-aut-reject-create-required-field-missing, cov90-aut-reject-cross-execution-expression, cov90-aut-reject-duplicate-code, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme, cov90-aut-reject-long-name-code, cov90-aut-reject-name-empty, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4, cov90-aut-reject-schedule-out-of-range-code, cov90-aut-reject-self-cycle, cov90-aut-reject-set-file, cov90-aut-reject-set-inactive, cov90-aut-reject-set-multi, cov90-aut-reject-set-type, cov90-aut-reject-set-unknown, cov90-aut-reject-too-many-conditions-code, cov90-aut-reject-unexpected-member | case_authored |
| 6.2 | 05_AUT-CUMULATIVE#6.2 | cov90-aut-unresolvable-module | case_authored |
| 6.2(a) | 05_AUT-CUMULATIVE#6.2(a) | aut-expanded-record-trigger-unresolvable | existing_direct_case |
| 6.2(b) | 05_AUT-CUMULATIVE#6.2(b) | cov90-aut-unresolvable-module | case_authored |
| 6.3 | 05_AUT-CUMULATIVE#6.3 | aut-expanded-action-create-record-unresolvable | existing_direct_case |
| 6.4 | 05_AUT-CUMULATIVE#6.4 | cov90-aut-reject-set-unknown | case_authored |
| 6.4(a) | 05_AUT-CUMULATIVE#6.4(a) | cov90-aut-reject-set-inactive, cov90-aut-reject-set-unknown | case_authored |
| 6.4(b) | 05_AUT-CUMULATIVE#6.4(b) | cov90-aut-reject-set-type | case_authored |
| 6.5 | 05_AUT-CUMULATIVE#6.5 | aut-expanded-condition-type-mismatch | existing_direct_case |
| 6.6 | 05_AUT-CUMULATIVE#6.6 | cov90-aut-reject-self-cycle | case_authored |
| 6.7 | 05_AUT-CUMULATIVE#6.7 | aut-expanded-expression-expression-too-long, aut-expanded-expression-forbidden-schedule-record, aut-expanded-expression-invalid-expression, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4 | case_authored |
| 6.8 | 05_AUT-CUMULATIVE#6.8 | cov90-aut-missing-actions, cov90-aut-missing-handle, cov90-aut-missing-name, cov90-aut-missing-run_as, cov90-aut-missing-trigger, cov90-aut-reject-assign-wrong-type, cov90-aut-reject-create-required-field-missing, cov90-aut-reject-cross-execution-expression, cov90-aut-reject-duplicate-code, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme, cov90-aut-reject-long-name-code, cov90-aut-reject-name-empty, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4, cov90-aut-reject-schedule-out-of-range-code, cov90-aut-reject-self-cycle, cov90-aut-reject-set-file, cov90-aut-reject-set-inactive, cov90-aut-reject-set-multi, cov90-aut-reject-set-type, cov90-aut-reject-set-unknown, cov90-aut-reject-too-many-conditions-code, cov90-aut-reject-unexpected-member | case_authored |
| 6.9 | 05_AUT-CUMULATIVE#6.9 | cov90-aut-reject-assign-wrong-type, cov90-aut-reject-create-required-field-missing, cov90-aut-reject-cross-execution-expression, cov90-aut-reject-duplicate-code, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme, cov90-aut-reject-long-name-code, cov90-aut-reject-name-empty, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4, cov90-aut-reject-schedule-out-of-range-code, cov90-aut-reject-self-cycle, cov90-aut-reject-set-file, cov90-aut-reject-set-inactive, cov90-aut-reject-set-multi, cov90-aut-reject-set-type, cov90-aut-reject-set-unknown, cov90-aut-reject-too-many-conditions-code, cov90-aut-reject-unexpected-member | case_authored |
| 6.10 | 05_AUT-CUMULATIVE#6.10 | cov90-aut-reject-assign-wrong-type, cov90-aut-reject-create-required-field-missing, cov90-aut-reject-cross-execution-expression, cov90-aut-reject-duplicate-code, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme, cov90-aut-reject-long-name-code, cov90-aut-reject-name-empty, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4, cov90-aut-reject-schedule-out-of-range-code, cov90-aut-reject-self-cycle, cov90-aut-reject-set-file, cov90-aut-reject-set-inactive, cov90-aut-reject-set-multi, cov90-aut-reject-set-type, cov90-aut-reject-set-unknown, cov90-aut-reject-too-many-conditions-code, cov90-aut-reject-unexpected-member | case_authored |
| 6.11 | 05_AUT-CUMULATIVE#6.11 | cov90-aut-reject-self-cycle | case_authored |
| 6.12 | 05_AUT-CUMULATIVE#6.12 | cov90-aut-reject-self-cycle | case_authored |
| 6.13 | 05_AUT-CUMULATIVE#6.13 | cov90-aut-cycle-enablement | case_authored |
| 6.14 | 05_AUT-CUMULATIVE#6.14 | cov90-aut-validation-error-code-catalog | case_authored |
| 6.14[REQUIRED] | 05_AUT-CUMULATIVE#6.14[REQUIRED] | cov90-aut-missing-actions, cov90-aut-missing-handle, cov90-aut-missing-name, cov90-aut-missing-run_as, cov90-aut-missing-trigger, cov90-aut-reject-create-required-field-missing | case_authored |
| 6.14[INVALID_FORMAT] | 05_AUT-CUMULATIVE#6.14[INVALID_FORMAT] | cov90-aut-reject-cross-execution-expression, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme, cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4 | case_authored |
| 6.14[INVALID_VALUE] | 05_AUT-CUMULATIVE#6.14[INVALID_VALUE] | cov90-aut-reject-assign-wrong-type, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due, cov90-aut-reject-name-empty, cov90-aut-reject-set-file, cov90-aut-reject-set-multi, cov90-aut-reject-set-type, cov90-aut-reject-set-unknown, cov90-aut-reject-unexpected-member | case_authored |
| 6.14[INACTIVE_VALUE] | 05_AUT-CUMULATIVE#6.14[INACTIVE_VALUE] | cov90-aut-reject-set-inactive | case_authored |
| 6.14[TOO_LONG] | 05_AUT-CUMULATIVE#6.14[TOO_LONG] | cov90-aut-reject-long-name-code | case_authored |
| 6.14[TOO_MANY_ITEMS] | 05_AUT-CUMULATIVE#6.14[TOO_MANY_ITEMS] | cov90-aut-reject-too-many-conditions-code | case_authored |
| 6.14[OUT_OF_RANGE] | 05_AUT-CUMULATIVE#6.14[OUT_OF_RANGE] | cov90-aut-reject-schedule-out-of-range-code | case_authored |
| 6.14[DUPLICATE] | 05_AUT-CUMULATIVE#6.14[DUPLICATE] | cov90-aut-reject-duplicate-code | case_authored |
| 6.14[CONFLICT] | 05_AUT-CUMULATIVE#6.14[CONFLICT] | cov90-aut-reject-self-cycle | case_authored |
| 6.15 | 05_AUT-CUMULATIVE#6.15 | cov90-aut-reject-self-cycle | case_authored |
| 6.15(a) | 05_AUT-CUMULATIVE#6.15(a) | cov90-aut-reject-self-cycle | case_authored |
| 6.15(b) | 05_AUT-CUMULATIVE#6.15(b) | cov90-aut-cycle-enablement | case_authored |
| 6.16 | 05_AUT-CUMULATIVE#6.16 | cov90-aut-reject-create-required-field-missing | case_authored |
| 6.16(a) | 05_AUT-CUMULATIVE#6.16(a) | cov90-aut-reject-create-required-field-missing | case_authored |
| 6.16(b) | 05_AUT-CUMULATIVE#6.16(b) | cov90-aut-create-null-runtime | case_authored |
| 6.16(c) | 05_AUT-CUMULATIVE#6.16(c) | cov90-aut-create-null-runtime | case_authored |
| 6.17 | 05_AUT-CUMULATIVE#6.17 | cov90-aut-cycle-activation | case_authored |
| 6.17(a) | 05_AUT-CUMULATIVE#6.17(a) | cov90-aut-cycle-activation | case_authored |
| 6.17(b) | 05_AUT-CUMULATIVE#6.17(b) | cov90-aut-cycle-activation | case_authored |
| 6.18 | 05_AUT-CUMULATIVE#6.18 | cov90-aut-cycle-enablement | case_authored |
| 6.18(a) | 05_AUT-CUMULATIVE#6.18(a) | cov90-aut-cycle-enablement | case_authored |
| 6.18(b) | 05_AUT-CUMULATIVE#6.18(b) | cov90-aut-cycle-enablement | case_authored |
| 6.19 | 05_AUT-CUMULATIVE#6.19 | cov90-aut-cycle-activation, cov90-aut-cycle-enablement | case_authored |
| 6.19(a) | 05_AUT-CUMULATIVE#6.19(a) | cov90-aut-cycle-activation, cov90-aut-cycle-enablement | case_authored |
| 6.19(b) | 05_AUT-CUMULATIVE#6.19(b) | cov90-aut-cycle-activation, cov90-aut-cycle-enablement | case_authored |
| 7.1 | 05_AUT-CUMULATIVE#7.1 | cov90-aut-model-and-versioning | case_authored |
| 7.2 | 05_AUT-CUMULATIVE#7.2 | cov90-aut-enabled-gate | case_authored |
| 7.3 | 05_AUT-CUMULATIVE#7.3 | cov90-aut-model-and-versioning | case_authored |
| 7.4 | 05_AUT-CUMULATIVE#7.4 | cov90-aut-model-and-versioning | case_authored |
| 7.5 | 05_AUT-CUMULATIVE#7.5 | cov90-aut-inflight-version-and-deactivate | case_authored |
| 7.6 | 05_AUT-CUMULATIVE#7.6 | cov90-aut-inflight-version-and-deactivate | case_authored |
| 7.7 | 05_AUT-CUMULATIVE#7.7 | cov90-aut-model-and-versioning | case_authored |
| 7.8 | 05_AUT-CUMULATIVE#7.8 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 7.9 | 05_AUT-CUMULATIVE#7.9 | cov90-aut-inflight-version-and-deactivate | case_authored |
| 7.10 | 05_AUT-CUMULATIVE#7.10 | cov90-aut-audit95-boundary | case_authored |
| 7.11 | 05_AUT-CUMULATIVE#7.11 | aut-admin-workflow-lifecycle | case_authored |
| 7.11(a) | 05_AUT-CUMULATIVE#7.11(a) | aut-expanded-activate-missing-if-match, aut-expanded-deactivate-missing-if-match, cov90-aut-model-and-versioning | case_authored |
| 7.11(b) | 05_AUT-CUMULATIVE#7.11(b) | cov90-aut-model-and-versioning | case_authored |
| 7.12 | 05_AUT-CUMULATIVE#7.12 | aut-expanded-activate-stale-if-match, aut-expanded-deactivate-stale-if-match, cov90-aut-model-and-versioning | case_authored |
| 7.13 | 05_AUT-CUMULATIVE#7.13 | aut-admin-workflow-lifecycle, aut-engine-refused-firing, aut-engine-skipped-firing, cov90-aut-enabled-gate, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-inflight-interrupt, cov90-aut-inflight-version-and-deactivate, cov90-aut-live-create-record, cov90-aut-live-skipped, cov90-aut-model-and-versioning, cov90-aut-oauth-expiry, cov90-aut-oauth-reuse, cov90-aut-oauth-revoked, cov90-aut-repeating-coalescing | case_authored |
| 7.14 | 05_AUT-CUMULATIVE#7.14 | cov90-aut-model-and-versioning | case_authored |
| 7.14(a) | 05_AUT-CUMULATIVE#7.14(a) | cov90-aut-model-and-versioning | case_authored |
| 7.14(b) | 05_AUT-CUMULATIVE#7.14(b) | cov90-aut-model-and-versioning | case_authored |
| 7.15 | 05_AUT-CUMULATIVE#7.15 | cov90-aut-enabled-gate, cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated, cov90-aut-live-create-record, cov90-aut-live-skipped, cov90-aut-model-and-versioning | case_authored |
| 7.16 | 05_AUT-CUMULATIVE#7.16 | cov90-aut-inflight-version-and-deactivate | case_authored |
| 7.17 | 05_AUT-CUMULATIVE#7.17 | cov90-aut-run-as-recheck | case_authored |
| 7.17(a) | 05_AUT-CUMULATIVE#7.17(a) | cov90-aut-run-as-recheck | case_authored |
| 7.17(b) | 05_AUT-CUMULATIVE#7.17(b) | cov90-aut-run-as-recheck | case_authored |
| 7.18 | 05_AUT-CUMULATIVE#7.18 | cov90-aut-enabled-gate | case_authored |
| 7.18(a) | 05_AUT-CUMULATIVE#7.18(a) | cov90-aut-enabled-gate, cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated | case_authored |
| 7.18(b) | 05_AUT-CUMULATIVE#7.18(b) | cov90-aut-enabled-gate | case_authored |
| 8.1 | 05_AUT-CUMULATIVE#8.1 | cov90-aut-action-assign, cov90-aut-action-create-record, cov90-aut-action-http-call, cov90-aut-action-send-mail, cov90-aut-action-set-field | case_authored |
| 8.2 | 05_AUT-CUMULATIVE#8.2 | cov90-aut-action-set-field | case_authored |
| 8.2(a) | 05_AUT-CUMULATIVE#8.2(a) | cov90-aut-action-set-field, cov90-aut-reject-set-file, cov90-aut-reject-set-multi | case_authored |
| 8.2(b) | 05_AUT-CUMULATIVE#8.2(b) | cov90-aut-effect-set_field | case_authored |
| 8.3 | 05_AUT-CUMULATIVE#8.3 | cov90-aut-action-create-record, cov90-aut-live-create-record | case_authored |
| 8.4 | 05_AUT-CUMULATIVE#8.4 | cov90-aut-action-send-mail | case_authored |
| 8.4(a) | 05_AUT-CUMULATIVE#8.4(a) | aut-expanded-action-mail-empty-recipients, aut-expanded-action-mail-missing-subject, aut-expanded-action-mail-too-many-recipients, cov90-aut-action-send-mail | case_authored |
| 8.4(b) | 05_AUT-CUMULATIVE#8.4(b) | 无 | needs_specific_case |
| 8.5 | 05_AUT-CUMULATIVE#8.5 | cov90-aut-action-assign | case_authored |
| 8.5(a) | 05_AUT-CUMULATIVE#8.5(a) | cov90-aut-action-assign, cov90-aut-reject-assign-wrong-type | case_authored |
| 8.5(b) | 05_AUT-CUMULATIVE#8.5(b) | cov90-aut-effect-assign | case_authored |
| 8.6 | 05_AUT-CUMULATIVE#8.6 | cov90-aut-action-http-call | case_authored |
| 8.6(a) | 05_AUT-CUMULATIVE#8.6(a) | cov90-aut-action-http-call | case_authored |
| 8.6(b) | 05_AUT-CUMULATIVE#8.6(b) | aut-expanded-action-http-body-not-object, aut-expanded-action-http-no-body, cov90-aut-action-http-call | case_authored |
| 8.6(c) | 05_AUT-CUMULATIVE#8.6(c) | cov90-aut-action-http-call | case_authored |
| 8.6(d) | 05_AUT-CUMULATIVE#8.6(d) | cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme | case_authored |
| 8.6(e) | 05_AUT-CUMULATIVE#8.6(e) | cov90-aut-reject-http-path-bound | case_authored |
| 8.6(f) | 05_AUT-CUMULATIVE#8.6(f) | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 8.7 | 05_AUT-CUMULATIVE#8.7 | cov90-aut-authority95-action-denied | case_authored |
| 8.7(a) | 05_AUT-CUMULATIVE#8.7(a) | cov90-aut-authority95-action-denied | case_authored |
| 8.7(b) | 05_AUT-CUMULATIVE#8.7(b) | cov90-aut-authority95-action-denied | case_authored |
| 8.8 | 05_AUT-CUMULATIVE#8.8 | cov90-aut-authority95-action-denied | case_authored |
| 8.8(a) | 05_AUT-CUMULATIVE#8.8(a) | cov90-aut-authority95-action-denied | case_authored |
| 8.8(b) | 05_AUT-CUMULATIVE#8.8(b) | cov90-aut-authority95-action-denied | case_authored |
| 8.9 | 05_AUT-CUMULATIVE#8.9 | cov90-aut-create-null-runtime, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 8.10 | 05_AUT-CUMULATIVE#8.10 | cov90-aut-create-null-runtime, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 8.11 | 05_AUT-CUMULATIVE#8.11 | cov90-aut-authority95-action-denied | case_authored |
| 8.12 | 05_AUT-CUMULATIVE#8.12 | 无 | needs_specific_case |
| 8.13 | 05_AUT-CUMULATIVE#8.13 | aut-expanded-action-invalid-kind, aut-expanded-action-missing-kind, cov90-aut-action-http-call | case_authored |
| 8.14 | 05_AUT-CUMULATIVE#8.14 | aut-expanded-action-schedule-assign, aut-expanded-action-schedule-set-field, cov90-aut-reject-forbidden-assign-record-deleted, cov90-aut-reject-forbidden-assign-schedule-due, cov90-aut-reject-forbidden-set_field-record-deleted, cov90-aut-reject-forbidden-set_field-schedule-due | case_authored |
| 8.15 | 05_AUT-CUMULATIVE#8.15 | 无 | needs_specific_case |
| 8.16 | 05_AUT-CUMULATIVE#8.16 | cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 8.17 | 05_AUT-CUMULATIVE#8.17 | cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4 | case_authored |
| 8.17(a) | 05_AUT-CUMULATIVE#8.17(a) | cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4 | case_authored |
| 8.17(b) | 05_AUT-CUMULATIVE#8.17(b) | cov90-aut-reject-non-string-expression-0, cov90-aut-reject-non-string-expression-1, cov90-aut-reject-non-string-expression-2, cov90-aut-reject-non-string-expression-3, cov90-aut-reject-non-string-expression-4 | case_authored |
| 8.18 | 05_AUT-CUMULATIVE#8.18 | cov90-aut-designer-own-schedule-history | case_authored |
| 8.19 | 05_AUT-CUMULATIVE#8.19 | 无 | needs_permission_and_account_fixture |
| 8.19(a) | 05_AUT-CUMULATIVE#8.19(a) | 无 | needs_permission_and_account_fixture |
| 8.19(b) | 05_AUT-CUMULATIVE#8.19(b) | 无 | needs_permission_and_account_fixture |
| 8.20 | 05_AUT-CUMULATIVE#8.20 | cov90-aut-authority95-action-denied | case_authored |
| 8.20(a) | 05_AUT-CUMULATIVE#8.20(a) | cov90-aut-authority95-deletion-denied | case_authored |
| 8.20(b) | 05_AUT-CUMULATIVE#8.20(b) | cov90-aut-authority95-action-denied | case_authored |
| 8.20(c) | 05_AUT-CUMULATIVE#8.20(c) | cov90-aut-authority95-action-denied | case_authored |
| 8.21 | 05_AUT-CUMULATIVE#8.21 | aut-expanded-http-path-absolute-origin, aut-expanded-http-path-backslash, aut-expanded-http-path-double-slash, aut-expanded-http-path-fragment, aut-expanded-http-path-parent, aut-expanded-http-path-query, aut-expanded-http-path-too-long, cov90-aut-reject-http-path-authority, cov90-aut-reject-http-path-backslash, cov90-aut-reject-http-path-bound, cov90-aut-reject-http-path-dot, cov90-aut-reject-http-path-fragment, cov90-aut-reject-http-path-parent, cov90-aut-reject-http-path-query, cov90-aut-reject-http-path-scheme | case_authored |
| 9.1 | 05_AUT-CUMULATIVE#9.1 | cov90-aut-expression-type-boolean, cov90-aut-expression-type-null, cov90-aut-expression-type-number, cov90-aut-expression-type-string | case_authored |
| 9.2 | 05_AUT-CUMULATIVE#9.2 | cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated, cov90-aut-snapshot-test | case_authored |
| 9.3 | 05_AUT-CUMULATIVE#9.3 | cov90-aut-expression-type-boolean, cov90-aut-expression-type-null, cov90-aut-expression-type-number, cov90-aut-expression-type-string | case_authored |
| 9.4 | 05_AUT-CUMULATIVE#9.4 | aut-expanded-expression-host-code | existing_direct_case |
| 9.5 | 05_AUT-CUMULATIVE#9.5 | aut-expanded-expression-network | existing_direct_case |
| 9.6 | 05_AUT-CUMULATIVE#9.6 | aut-expanded-expression-filesystem | existing_direct_case |
| 9.7 | 05_AUT-CUMULATIVE#9.7 | aut-expanded-expression-runtime-configuration, cov90-aut-expression-failure-sanitization | case_authored |
| 9.8 | 05_AUT-CUMULATIVE#9.8 | 无 | blocked_by_missing_expression_annex |
| 9.9 | 05_AUT-CUMULATIVE#9.9 | 无 | blocked_by_missing_expression_annex |
| 9.10 | 05_AUT-CUMULATIVE#9.10 | 无 | blocked_by_missing_expression_annex |
| 9.11 | 05_AUT-CUMULATIVE#9.11 | cov90-aut-expression-failure-sanitization | case_authored |
| 9.11(a) | 05_AUT-CUMULATIVE#9.11(a) | cov90-aut-expression-failure-sanitization | case_authored |
| 9.11(b) | 05_AUT-CUMULATIVE#9.11(b) | cov90-aut-expression-failure-sanitization | case_authored |
| 9.12 | 05_AUT-CUMULATIVE#9.12 | cov90-aut-reject-cross-execution-expression | case_authored |
| 10.1 | 05_AUT-CUMULATIVE#10.1 | aut-engine-refused-firing, aut-engine-skipped-firing, cov90-aut-event-created, cov90-aut-event-deleted, cov90-aut-event-updated, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-live-create-record, cov90-aut-live-skipped, cov90-aut-oauth-expiry, cov90-aut-oauth-reuse, cov90-aut-oauth-revoked | case_authored |
| 10.2 | 05_AUT-CUMULATIVE#10.2 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.3 | 05_AUT-CUMULATIVE#10.3 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.3(a) | 05_AUT-CUMULATIVE#10.3(a) | cov90-aut-effect-assign, cov90-aut-effect-set_field, cov90-aut-live-create-record | case_authored |
| 10.3(b) | 05_AUT-CUMULATIVE#10.3(b) | aut-engine-refused-history | existing_direct_case |
| 10.3(c) | 05_AUT-CUMULATIVE#10.3(c) | cov90-aut-live-skipped | case_authored |
| 10.3(d) | 05_AUT-CUMULATIVE#10.3(d) | cov90-aut-inflight-interrupt, cov90-aut-inflight-version-and-deactivate | case_authored |
| 10.4 | 05_AUT-CUMULATIVE#10.4 | aut-engine-skipped-history, cov90-aut-live-skipped | case_authored |
| 10.5 | 05_AUT-CUMULATIVE#10.5 | aut-engine-refused-history-immutable, aut-engine-skipped-history-immutable | existing_direct_case |
| 10.6 | 05_AUT-CUMULATIVE#10.6 | aut-engine-refused-restart-persistence, aut-engine-skipped-restart-persistence, cov90-aut-live-create-record-restart, cov90-aut-live-skipped-restart | case_authored |
| 10.7 | 05_AUT-CUMULATIVE#10.7 | aut-engine-refused-history, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 10.8 | 05_AUT-CUMULATIVE#10.8 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 10.9 | 05_AUT-CUMULATIVE#10.9 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 10.10 | 05_AUT-CUMULATIVE#10.10 | cov90-aut-inflight-interrupt | case_authored |
| 10.11 | 05_AUT-CUMULATIVE#10.11 | cov90-aut-execution-full-field-presence | case_authored |
| 10.11[execution_id] | 05_AUT-CUMULATIVE#10.11[execution_id] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[workflow_id] | 05_AUT-CUMULATIVE#10.11[workflow_id] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[workflow_version] | 05_AUT-CUMULATIVE#10.11[workflow_version] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[trigger_id] | 05_AUT-CUMULATIVE#10.11[trigger_id] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[event_type] | 05_AUT-CUMULATIVE#10.11[event_type] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[resource_type, resource_id] | 05_AUT-CUMULATIVE#10.11[resource_type, resource_id] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[conditions] | 05_AUT-CUMULATIVE#10.11[conditions] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[actions] | 05_AUT-CUMULATIVE#10.11[actions] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[result] | 05_AUT-CUMULATIVE#10.11[result] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[started_at, ended_at] | 05_AUT-CUMULATIVE#10.11[started_at, ended_at] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.11[error] | 05_AUT-CUMULATIVE#10.11[error] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 10.12 | 05_AUT-CUMULATIVE#10.12 | aut-engine-refused-history, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-live-create-record | case_authored |
| 10.13 | 05_AUT-CUMULATIVE#10.13 | aut-engine-refused-history, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-live-skipped | case_authored |
| 10.14 | 05_AUT-CUMULATIVE#10.14 | cov90-aut-condition95-null-failure | case_authored |
| 10.14(a) | 05_AUT-CUMULATIVE#10.14(a) | cov90-aut-condition95-null-failure | case_authored |
| 10.14(b) | 05_AUT-CUMULATIVE#10.14(b) | cov90-aut-condition95-null-failure | case_authored |
| 10.15 | 05_AUT-CUMULATIVE#10.15 | cov90-aut-live-create-record | case_authored |
| 10.15(a) | 05_AUT-CUMULATIVE#10.15(a) | cov90-aut-live-create-record | case_authored |
| 10.15(b) | 05_AUT-CUMULATIVE#10.15(b) | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 10.15(c) | 05_AUT-CUMULATIVE#10.15(c) | aut-engine-refused-history, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 10.16 | 05_AUT-CUMULATIVE#10.16 | aut-engine-refused-history, cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-oauth-reuse, cov90-aut-oauth-revoked | case_authored |
| 10.17 | 05_AUT-CUMULATIVE#10.17 | cov90-aut-inflight-interrupt | case_authored |
| 10.17(a) | 05_AUT-CUMULATIVE#10.17(a) | cov90-aut-inflight-interrupt | case_authored |
| 10.17(b) | 05_AUT-CUMULATIVE#10.17(b) | cov90-aut-inflight-interrupt | case_authored |
| 10.17(c) | 05_AUT-CUMULATIVE#10.17(c) | cov90-aut-inflight-interrupt | case_authored |
| 10.17(d) | 05_AUT-CUMULATIVE#10.17(d) | cov90-aut-inflight-interrupt | case_authored |
| 11.1 | 05_AUT-CUMULATIVE#11.1 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 11.2 | 05_AUT-CUMULATIVE#11.2 | cov90-aut-repeating-coalescing | case_authored |
| 11.3 | 05_AUT-CUMULATIVE#11.3 | cov90-aut-reject-schedule-out-of-range-code, cov90-aut-repeating-coalescing | case_authored |
| 11.4 | 05_AUT-CUMULATIVE#11.4 | 无 | needs_specific_case |
| 11.5 | 05_AUT-CUMULATIVE#11.5 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 11.5(a) | 05_AUT-CUMULATIVE#11.5(a) | aut-engine-refused-restart-persistence, aut-engine-refused-single-occurrence, aut-engine-skipped-restart-persistence, aut-engine-skipped-single-occurrence, cov90-aut-live-create-record, cov90-aut-live-create-record-restart, cov90-aut-live-skipped, cov90-aut-live-skipped-restart | case_authored |
| 11.5(b) | 05_AUT-CUMULATIVE#11.5(b) | cov90-aut-repeating-coalescing | case_authored |
| 11.5(c) | 05_AUT-CUMULATIVE#11.5(c) | cov90-aut-repeating-coalescing | case_authored |
| 11.6 | 05_AUT-CUMULATIVE#11.6 | cov90-aut-inflight-interrupt | case_authored |
| 11.7 | 05_AUT-CUMULATIVE#11.7 | 无 | needs_specific_case |
| 11.8 | 05_AUT-CUMULATIVE#11.8 | cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.9 | 05_AUT-CUMULATIVE#11.9 | cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.10 | 05_AUT-CUMULATIVE#11.10 | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.11 | 05_AUT-CUMULATIVE#11.11 | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.11(a) | 05_AUT-CUMULATIVE#11.11(a) | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.11(b) | 05_AUT-CUMULATIVE#11.11(b) | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 11.12 | 05_AUT-CUMULATIVE#11.12 | cov90-aut-http-outage | case_authored |
| 11.13 | 05_AUT-CUMULATIVE#11.13 | cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token-twice, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 11.14 | 05_AUT-CUMULATIVE#11.14 | cov90-aut-inflight-interrupt | case_authored |
| 11.15 | 05_AUT-CUMULATIVE#11.15 | cov90-aut-repeating-coalescing | case_authored |
| 11.15(a) | 05_AUT-CUMULATIVE#11.15(a) | aut-expanded-schedule-at-no-offset, aut-expanded-schedule-both-forms, aut-expanded-schedule-every-59, aut-expanded-schedule-every-fraction, aut-expanded-schedule-every-zero, aut-expanded-schedule-no-form, aut-expanded-schedule-starts-at-no-offset, cov90-aut-reject-schedule-out-of-range-code | case_authored |
| 11.15(b) | 05_AUT-CUMULATIVE#11.15(b) | cov90-aut-repeating-coalescing | case_authored |
| 11.16 | 05_AUT-CUMULATIVE#11.16 | cov90-aut-http-outage | case_authored |
| 11.16(a) | 05_AUT-CUMULATIVE#11.16(a) | cov90-aut-http-outage | case_authored |
| 11.16(b) | 05_AUT-CUMULATIVE#11.16(b) | cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 11.17 | 05_AUT-CUMULATIVE#11.17 | cov90-aut-repeating-coalescing | case_authored |
| 11.18 | 05_AUT-CUMULATIVE#11.18 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 11.19 | 05_AUT-CUMULATIVE#11.19 | cov90-aut-repeating-coalescing | case_authored |
| 11.19(a) | 05_AUT-CUMULATIVE#11.19(a) | cov90-aut-repeating-coalescing | case_authored |
| 11.19(b) | 05_AUT-CUMULATIVE#11.19(b) | cov90-aut-repeating-coalescing | case_authored |
| 11.19(c) | 05_AUT-CUMULATIVE#11.19(c) | 无 | needs_specific_case |
| 11.20 | 05_AUT-CUMULATIVE#11.20 | cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 12.1 | 05_AUT-CUMULATIVE#12.1 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.2 | 05_AUT-CUMULATIVE#12.2 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.3 | 05_AUT-CUMULATIVE#12.3 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.4 | 05_AUT-CUMULATIVE#12.4 | cov90-aut-oauth-expiry | case_authored |
| 12.5 | 05_AUT-CUMULATIVE#12.5 | cov90-aut-http-redirect | case_authored |
| 12.6 | 05_AUT-CUMULATIVE#12.6 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.7 | 05_AUT-CUMULATIVE#12.7 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.8 | 05_AUT-CUMULATIVE#12.8 | cov90-aut-http-insufficient-scope | case_authored |
| 12.9 | 05_AUT-CUMULATIVE#12.9 | cov90-aut-http-invalid-client | case_authored |
| 12.10 | 05_AUT-CUMULATIVE#12.10 | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage | case_authored |
| 12.11 | 05_AUT-CUMULATIVE#12.11 | cov90-aut-http-invalid-token-then-outage, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 12.12 | 05_AUT-CUMULATIVE#12.12 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.13 | 05_AUT-CUMULATIVE#12.13 | cov90-aut-oauth-revoked | case_authored |
| 12.14 | 05_AUT-CUMULATIVE#12.14 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.15 | 05_AUT-CUMULATIVE#12.15 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.15(a) | 05_AUT-CUMULATIVE#12.15(a) | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-oauth-expiry, cov90-aut-oauth-reuse | case_authored |
| 12.15(b) | 05_AUT-CUMULATIVE#12.15(b) | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 12.16 | 05_AUT-CUMULATIVE#12.16 | cov90-aut-http-accepted-202, cov90-aut-http-accepted-204 | case_authored |
| 12.16(a) | 05_AUT-CUMULATIVE#12.16(a) | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204 | case_authored |
| 12.16(b) | 05_AUT-CUMULATIVE#12.16(b) | cov90-aut-http-redirect, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.17 | 05_AUT-CUMULATIVE#12.17 | cov90-aut-http-invalid-token | case_authored |
| 12.17(a) | 05_AUT-CUMULATIVE#12.17(a) | cov90-aut-http-invalid-token | case_authored |
| 12.17(b) | 05_AUT-CUMULATIVE#12.17(b) | cov90-aut-http-invalid-token-then-outage | case_authored |
| 12.17(c) | 05_AUT-CUMULATIVE#12.17(c) | cov90-aut-http-invalid-token-then-outage | case_authored |
| 12.18 | 05_AUT-CUMULATIVE#12.18 | 无 | needs_specific_case |
| 12.19 | 05_AUT-CUMULATIVE#12.19 | cov90-aut-oauth-reuse | case_authored |
| 12.19(a) | 05_AUT-CUMULATIVE#12.19(a) | cov90-aut-oauth-reuse | case_authored |
| 12.19(b) | 05_AUT-CUMULATIVE#12.19(b) | cov90-aut-oauth-expiry, cov90-aut-oauth-revoked | case_authored |
| 12.20 | 05_AUT-CUMULATIVE#12.20 | cov90-aut-http-invalid-token-twice | case_authored |
| 12.21 | 05_AUT-CUMULATIVE#12.21 | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500 | case_authored |
| 12.21(a) | 05_AUT-CUMULATIVE#12.21(a) | cov90-aut-http-accepted, cov90-aut-http-accepted-202, cov90-aut-http-accepted-204, cov90-aut-http-insufficient-scope, cov90-aut-http-invalid-client, cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-redirect, cov90-aut-http-transient, cov90-aut-http-unclassified-400, cov90-aut-http-unclassified-500, cov90-aut-oauth-expiry, cov90-aut-oauth-reuse | case_authored |
| 12.21(b) | 05_AUT-CUMULATIVE#12.21(b) | cov90-aut-http-invalid-token, cov90-aut-http-invalid-token-then-outage, cov90-aut-http-invalid-token-twice, cov90-aut-http-outage, cov90-aut-http-transient | case_authored |
| 12.22 | 05_AUT-CUMULATIVE#12.22 | cov90-aut-oauth-revoked | case_authored |
| 12.22(a) | 05_AUT-CUMULATIVE#12.22(a) | 无 | needs_specific_case |
| 12.22(b) | 05_AUT-CUMULATIVE#12.22(b) | cov90-aut-oauth-revoked | case_authored |
| 13.1 | 05_AUT-CUMULATIVE#13.1 | cov90-aut-clock-observation | case_authored |
| 13.2 | 05_AUT-CUMULATIVE#13.2 | 无 | needs_specific_case |
| 13.3 | 05_AUT-CUMULATIVE#13.3 | cov90-aut-execution-clock-source | case_authored |
| 13.4 | 05_AUT-CUMULATIVE#13.4 | cov90-aut-clock-observation, cov90-aut-future-under-benchmark | case_authored |
| 13.5 | 05_AUT-CUMULATIVE#13.5 | cov90-aut-future-under-benchmark | case_authored |
| 13.6 | 05_AUT-CUMULATIVE#13.6 | cov90-aut-clock-observation | case_authored |
| 13.6(a) | 05_AUT-CUMULATIVE#13.6(a) | cov90-aut-clock-observation | case_authored |
| 13.6(b) | 05_AUT-CUMULATIVE#13.6(b) | cov90-aut-clock-observation | case_authored |
| 13.7 | 05_AUT-CUMULATIVE#13.7 | cov90-aut-future-under-benchmark | case_authored |
| 13.7(a) | 05_AUT-CUMULATIVE#13.7(a) | 无 | needs_specific_case |
| 13.7(b) | 05_AUT-CUMULATIVE#13.7(b) | cov90-aut-clock-observation, cov90-aut-future-under-benchmark | case_authored |
| 13.8 | 05_AUT-CUMULATIVE#13.8 | aut-workflow-startup-inputs | case_authored |
| 13.9 | 05_AUT-CUMULATIVE#13.9 | cov90-aut-clock-rollback-startup | case_authored |
| 13.9(a) | 05_AUT-CUMULATIVE#13.9(a) | cov90-aut-clock-rollback-startup | case_authored |
| 13.9(b) | 05_AUT-CUMULATIVE#13.9(b) | 无 | needs_specific_case |
| 14.1 | 05_AUT-CUMULATIVE#14.1 | aut-admin-workflow-lifecycle, cov90-aut-unknown-automation-path | case_authored |
| 14.2 | 05_AUT-CUMULATIVE#14.2 | aut-admin-workflow-lifecycle | case_authored |
| 14.2[GET /api/v1/admin/workflows] | 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflows] | aut-admin-listing-validation | case_authored |
| 14.2[POST /api/v1/admin/workflows] | 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows] | aut-admin-workflow-lifecycle | case_authored |
| 14.2[GET /api/v1/admin/workflows/{workflow_id}] | 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflows/{workflow_id}] | cov90-aut-model-and-versioning | case_authored |
| 14.2[PATCH /api/v1/admin/workflows/{workflow_id}] | 05_AUT-CUMULATIVE#14.2[PATCH /api/v1/admin/workflows/{workflow_id}] | cov90-aut-model-and-versioning | case_authored |
| 14.2[POST /api/v1/admin/workflows/{workflow_id}/test] | 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/test] | cov90-aut-snapshot-test | case_authored |
| 14.2[POST /api/v1/admin/workflows/{workflow_id}/activate] | 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/activate] | cov90-aut-model-and-versioning | case_authored |
| 14.2[POST /api/v1/admin/workflows/{workflow_id}/deactivate] | 05_AUT-CUMULATIVE#14.2[POST /api/v1/admin/workflows/{workflow_id}/deactivate] | cov90-aut-model-and-versioning | case_authored |
| 14.2[GET /api/v1/admin/workflow-executions] | 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflow-executions] | aut-admin-listing-validation | case_authored |
| 14.2[GET /api/v1/admin/workflow-executions/{execution_id}] | 05_AUT-CUMULATIVE#14.2[GET /api/v1/admin/workflow-executions/{execution_id}] | aut-engine-refused-history, aut-engine-skipped-history, cov90-aut-live-create-record, cov90-aut-live-skipped | case_authored |
| 14.3 | 05_AUT-CUMULATIVE#14.3 | cov90-aut-condition-contains-12, cov90-aut-condition-contains-13, cov90-aut-condition-eq-0, cov90-aut-condition-eq-1, cov90-aut-condition-gt-8, cov90-aut-condition-gt-9, cov90-aut-condition-gte-10, cov90-aut-condition-gte-11, cov90-aut-condition-in-18, cov90-aut-condition-in-19, cov90-aut-condition-is_not_set-16, cov90-aut-condition-is_not_set-17, cov90-aut-condition-is_set-14, cov90-aut-condition-is_set-15, cov90-aut-condition-lt-4, cov90-aut-condition-lt-5, cov90-aut-condition-lte-6, cov90-aut-condition-lte-7, cov90-aut-condition-neq-2, cov90-aut-condition-neq-3, cov90-aut-test-no-http-effect | case_authored |
| 14.4 | 05_AUT-CUMULATIVE#14.4 | cov90-aut-snapshot-test | case_authored |
| 14.5 | 05_AUT-CUMULATIVE#14.5 | cov90-aut-snapshot-test | case_authored |
| 14.6 | 05_AUT-CUMULATIVE#14.6 | cov90-aut-test-no-http-effect | case_authored |
| 14.7 | 05_AUT-CUMULATIVE#14.7 | aut-engine-refused-firing, aut-engine-skipped-firing | existing_direct_case |
| 14.8 | 05_AUT-CUMULATIVE#14.8 | cov90-aut-list-workflow-executions | case_authored |
| 14.9 | 05_AUT-CUMULATIVE#14.9 | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.9(a) | 05_AUT-CUMULATIVE#14.9(a) | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.9(b) | 05_AUT-CUMULATIVE#14.9(b) | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.10 | 05_AUT-CUMULATIVE#14.10 | cov90-aut-denied-write-no-change, cov90-aut-designer-foreign-workflow, cov90-aut-unauthorized-get-event-types, cov90-aut-unauthorized-get-workflow-executions, cov90-aut-unauthorized-get-workflows, cov90-aut-unauthorized-post-workflows | case_authored |
| 14.11 | 05_AUT-CUMULATIVE#14.11 | cov90-aut-audit95-boundary | case_authored |
| 14.12 | 05_AUT-CUMULATIVE#14.12 | cov90-aut-event-catalog-exact | case_authored |
| 14.12(a) | 05_AUT-CUMULATIVE#14.12(a) | cov90-aut-event-catalog-exact | case_authored |
| 14.12(b) | 05_AUT-CUMULATIVE#14.12(b) | cov90-aut-unknown-automation-path | case_authored |
| 14.13 | 05_AUT-CUMULATIVE#14.13 | cov90-aut-schedule-event-shape | case_authored |
| 14.13(a) | 05_AUT-CUMULATIVE#14.13(a) | cov90-aut-record-extra-member, cov90-aut-snapshot-test | case_authored |
| 14.13(b) | 05_AUT-CUMULATIVE#14.13(b) | aut-expanded-schedule-test-array, aut-expanded-schedule-test-empty, aut-expanded-schedule-test-event-member, aut-expanded-schedule-test-null, aut-expanded-schedule-test-unexpected | existing_direct_case |
| 14.13(c) | 05_AUT-CUMULATIVE#14.13(c) | cov90-aut-wrong-change-kind | case_authored |
| 14.13(d) | 05_AUT-CUMULATIVE#14.13(d) | cov90-aut-test-generated-actor | case_authored |
| 14.13(e) | 05_AUT-CUMULATIVE#14.13(e) | cov90-aut-test-generated-resource_type | case_authored |
| 14.13(f) | 05_AUT-CUMULATIVE#14.13(f) | cov90-aut-record-field-type | case_authored |
| 14.13(g) | 05_AUT-CUMULATIVE#14.13(g) | cov90-aut-test-field-file, cov90-aut-test-field-inactive, cov90-aut-test-field-many, cov90-aut-test-field-unknown | case_authored |
| 14.13(h) | 05_AUT-CUMULATIVE#14.13(h) | cov90-aut-snapshot-test | case_authored |
| 14.13(i) | 05_AUT-CUMULATIVE#14.13(i) | cov90-aut-test-generated-occurred_at | case_authored |
| 14.13(j) | 05_AUT-CUMULATIVE#14.13(j) | cov90-aut-schedule-event-shape | case_authored |
| 14.14 | 05_AUT-CUMULATIVE#14.14 | aut-admin-listing-validation | case_authored |
| 14.14[GET /api/v1/admin/workflows] | 05_AUT-CUMULATIVE#14.14[GET /api/v1/admin/workflows] | cov90-aut-list-workflows | case_authored |
| 14.14[GET /api/v1/admin/workflow-executions] | 05_AUT-CUMULATIVE#14.14[GET /api/v1/admin/workflow-executions] | cov90-aut-list-workflow-executions | case_authored |
| 14.15 | 05_AUT-CUMULATIVE#14.15 | cov90-aut-workflow-event-filter | case_authored |
| 14.16 | 05_AUT-CUMULATIVE#14.16 | cov90-aut-listing-tail-and-ties | case_authored |
| 14.17 | 05_AUT-CUMULATIVE#14.17 | cov90-aut-non-list-reads | case_authored |
| 14.18 | 05_AUT-CUMULATIVE#14.18 | cov90-aut-administrator-other-workflow | case_authored |
| 14.18(a) | 05_AUT-CUMULATIVE#14.18(a) | cov90-aut-administrator-other-workflow | case_authored |
| 14.18(b) | 05_AUT-CUMULATIVE#14.18(b) | cov90-aut-designer-foreign-workflow, cov90-aut-designer-own-list, cov90-aut-designer-own-read | case_authored |
| 14.18(c) | 05_AUT-CUMULATIVE#14.18(c) | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.18(d) | 05_AUT-CUMULATIVE#14.18(d) | cov90-aut-designer-own-schedule-history | case_authored |
| 14.18(e) | 05_AUT-CUMULATIVE#14.18(e) | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.18(f) | 05_AUT-CUMULATIVE#14.18(f) | cov90-aut-authority95-execution-read-revocation | case_authored |
| 14.19 | 05_AUT-CUMULATIVE#14.19 | cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.19(a) | 05_AUT-CUMULATIVE#14.19(a) | aut-expanded-workflow-executions-page-size-valid-1, aut-expanded-workflow-executions-page-size-valid-100, aut-expanded-workflows-page-size-valid-1, aut-expanded-workflows-page-size-valid-100, cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.19(b) | 05_AUT-CUMULATIVE#14.19(b) | cov90-aut-list-workflows | case_authored |
| 14.19(c) | 05_AUT-CUMULATIVE#14.19(c) | cov90-aut-paging-token-relations | case_authored |
| 14.19(d) | 05_AUT-CUMULATIVE#14.19(d) | cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.19(e) | 05_AUT-CUMULATIVE#14.19(e) | cov90-aut-listing-tail-and-ties | case_authored |
| 14.20 | 05_AUT-CUMULATIVE#14.20 | cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.20(a) | 05_AUT-CUMULATIVE#14.20(a) | cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.20(b) | 05_AUT-CUMULATIVE#14.20(b) | cov90-aut-list-workflow-executions, cov90-aut-list-workflows | case_authored |
| 14.21 | 05_AUT-CUMULATIVE#14.21 | cov90-aut-parameter-error-shapes | case_authored |
| 14.21(a) | 05_AUT-CUMULATIVE#14.21(a) | aut-expanded-workflow-executions-page-size-above, aut-expanded-workflow-executions-page-size-fraction, aut-expanded-workflow-executions-page-size-letters, aut-expanded-workflow-executions-page-size-negative, aut-expanded-workflow-executions-page-size-zero, aut-expanded-workflows-page-size-above, aut-expanded-workflows-page-size-fraction, aut-expanded-workflows-page-size-letters, aut-expanded-workflows-page-size-negative, aut-expanded-workflows-page-size-zero, cov90-aut-parameter-error-shapes | case_authored |
| 14.21(b) | 05_AUT-CUMULATIVE#14.21(b) | aut-expanded-workflow-executions-unsupported-sort, aut-expanded-workflows-unsupported-sort, cov90-aut-parameter-error-shapes | case_authored |
| 14.22 | 05_AUT-CUMULATIVE#14.22 | cov90-aut-invalid-page-workflow-executions-not-a-token, cov90-aut-invalid-page-workflow-executions-wrong-format, cov90-aut-invalid-page-workflows-not-a-token, cov90-aut-invalid-page-workflows-wrong-format | case_authored |
| 14.22(a) | 05_AUT-CUMULATIVE#14.22(a) | cov90-aut-paging-token-relations | case_authored |
| 14.22(b) | 05_AUT-CUMULATIVE#14.22(b) | cov90-aut-invalid-page-workflow-executions-not-a-token, cov90-aut-invalid-page-workflow-executions-wrong-format, cov90-aut-invalid-page-workflows-not-a-token, cov90-aut-invalid-page-workflows-wrong-format, cov90-aut-paging-token-relations | case_authored |
| 14.23 | 05_AUT-CUMULATIVE#14.23 | cov90-aut-paging-token-relations | case_authored |
| 14.23(a) | 05_AUT-CUMULATIVE#14.23(a) | cov90-aut-list-workflow-executions, cov90-aut-list-workflows, cov90-aut-paging-token-relations | case_authored |
| 14.23(b) | 05_AUT-CUMULATIVE#14.23(b) | cov90-aut-paging-token-relations | case_authored |
| 14.24 | 05_AUT-CUMULATIVE#14.24 | cov90-aut-event-catalog-exact | case_authored |
| 15.1 | 05_AUT-CUMULATIVE#15.1 | aut-empty-provisioning | case_authored |
| 15.2 | 05_AUT-CUMULATIVE#15.2 | aut-empty-provisioning | case_authored |
| 15.3 | 05_AUT-CUMULATIVE#15.3 | cov90-aut-repeat-startup-no-new-workflows | case_authored |
| 16.1 | 05_AUT-CUMULATIVE#16.1 | data-delivery-and-health | case_authored |
| 16.2 | 05_AUT-CUMULATIVE#16.2 | aut-delivery-notes | case_authored |
| 16.3 | 05_AUT-CUMULATIVE#16.3 | aut-delivery-notes | case_authored |
| 16.4 | 05_AUT-CUMULATIVE#16.4 | aut-delivery-notes | case_authored |
| 16.5 | 05_AUT-CUMULATIVE#16.5 | aut-delivery-notes | case_authored |
| 16.6 | 05_AUT-CUMULATIVE#16.6 | aut-delivery-notes | case_authored |
| 16.7 | 05_AUT-CUMULATIVE#16.7 | aut-delivery-notes | case_authored |
| 16.8 | 05_AUT-CUMULATIVE#16.8 | aut-delivery-notes | case_authored |
| 16.9 | 05_AUT-CUMULATIVE#16.9 | aut-delivery-notes | case_authored |
| 16.10 | 05_AUT-CUMULATIVE#16.10 | aut-delivery-notes | case_authored |
| 16.11 | 05_AUT-CUMULATIVE#16.11 | cov90-aut-notes-source-locator-validity | case_authored |
| 17.1 | 05_AUT-CUMULATIVE#17.1 | 无 | execution_frame_or_context_review |
| 17.2 | 05_AUT-CUMULATIVE#17.2 | 无 | execution_frame_or_context_review |
| 17.3 | 05_AUT-CUMULATIVE#17.3 | 无 | execution_frame_or_context_review |
| 17.4 | 05_AUT-CUMULATIVE#17.4 | 无 | execution_frame_or_context_review |
| 17.5 | 05_AUT-CUMULATIVE#17.5 | 无 | execution_frame_or_context_review |
| 17.6 | 05_AUT-CUMULATIVE#17.6 | 无 | execution_frame_or_context_review |
| 17.7 | 05_AUT-CUMULATIVE#17.7 | cov90-aut-inflight-interrupt | case_authored |
| 17.8 | 05_AUT-CUMULATIVE#17.8 | 无 | execution_frame_or_context_review |
| 17.9 | 05_AUT-CUMULATIVE#17.9 | 无 | execution_frame_or_context_review |
| 17.10 | 05_AUT-CUMULATIVE#17.10 | cov90-aut-database-recovery | case_authored |
| 17.11 | 05_AUT-CUMULATIVE#17.11 | 无 | execution_frame_or_context_review |
