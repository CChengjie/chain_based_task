# 首次独立评测：持久化探针恢复失败分析

本次运行：`20261013072346-36095-1331015822-candidate`。本分析仅读取证据、评测源码、候选迁移及该次专属 PostgreSQL 容器日志；未执行 SQL、候选代码或探针，未修改候选/evaluator，未重跑评测。

## 结论

恢复失败由评测器的 identity 列兼容性缺陷造成，不能据此认定候选丢失/覆盖产品记录。候选采用 PostgreSQL 合法的 `GENERATED ALWAYS AS IDENTITY` 主键；探针恢复 SQL 错误地向该列赋值，PostgreSQL 明确拒绝。

## 直接证据

`requests/fnd-persistence-156.json` 显示：

- 成功发现 `public.help_content`，身份列为 `id`，八个上下文，JSONB 内容；`database_product_binding=true`。
- `restart`、`force_recreate`、`repeat_startup` 三次观测的 `records_preserved` 和 `api_content_preserved` 全部为 true，提交与重读快照哈希完全一致。
- 仅恢复清理失败：`original_record_restored=false`，随后改写为 `status=probe_error`、`passed=null`。

只读查询本次 Compose project 标签定位其 PostgreSQL 容器，再读取 Docker 日志，取得原始错误（评测执行期间证据目录的 `postgres.log` 尚为空）：

```text
2026-10-13 07:24:40.063 UTC [175] ERROR:  column "id" can only be updated to DEFAULT
2026-10-13 07:24:40.063 UTC [175] DETAIL:  Column "id" is an identity column defined as GENERATED ALWAYS.
```

## 源码因果链

1. `ref-answer/customer-system/migrations/001_foundation.sql:6` 定义 `id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY`。
2. `evaluation/lib/fnd_persistence_probe.py:117` 只读取 `pg_attribute.attgenerated`，未读取 identity 专用属性 `attidentity`。identity 列不因此成为生成表达式列，故不会被现有 `generated` 筛选排除。
3. `restore()` 第 200–203 行选择所有非 `attgenerated` 列，生成 `UPDATE ... SET ("id",...)=(SELECT "id",... FROM jsonb_populate_record(...))`。ALWAYS identity 不允许显式更新成普通值，即使是原值也会拒绝。
4. `command()` 丢弃失败命令的 stderr；恢复异常又在第 272–280 行被折叠成通用 `cleanup_error`，掩盖了原始 SQL 错误。原始内容未成功恢复，不应将本次探针写成完整 PASS。
5. `run.sh:4001` 将探针退出码 2 标成 `fixture.persistence` 基础设施/探针错误。四条断言均要求 `.status=="observed"`，因此会失败：`fnd.pg.product-binding`、`fnd.pg.restart-preserved`、`fnd.pg.recreate-preserved`、`fnd.pg.repeat-preserved`。这些 FAIL 在本次记录中不是四个独立产品缺陷。

## 对本轮 benchmark 的影响

保留此次原始运行和所有评分输出，不将上述四条失败解释为产品持久化失败，也不手工改为 PASS。它们的主体行为观测通过，但探针恢复失败使运行证据不完整，并可能影响后续依赖原始内容的检查。最终状态和总分以 runner 完成后的 `summary.json` 如实记录。

这不是重启 Docker 或修复网络能够解决的环境瞬态问题。修复需要修改 evaluator；在本轮“候选/evaluator 哈希不变、首次评分”的协议下，不据此重跑或择优取分。

后续单独修复 evaluator 时，应识别 `attidentity`，避免恢复时重写未被探针修改的主键/identity 列，保留全记录快照一致性校验，并保存经过脱敏的底层 SQL 错误。应以 `GENERATED ALWAYS AS IDENTITY` 布局补兼容性回归；这些是后续建议，本轮未实施。
