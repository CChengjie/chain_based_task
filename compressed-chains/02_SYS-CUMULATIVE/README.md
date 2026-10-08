# SYS 累计节点

本节点实现 SYS-01–05。入口和目录用途如下：

```text
02_SYS-CUMULATIVE/
├── README.md
├── task.yaml
├── B/                 上一节点 FND 的 reference
├── R/                 当前 workorder 与 Contract DAG
├── ref-answer/        当前 SYS reference 和实现限制说明
├── evaluation/        唯一评测入口及其依赖
└── authoring/         历史需求原文和需求整理表
```

配置检查（从仓库根目录执行）：

```sh
bash compressed-chains/02_SYS-CUMULATIVE/evaluation/run.sh --validate-only
```

产品评测（同样从仓库根目录执行）：

```sh
bash compressed-chains/02_SYS-CUMULATIVE/evaluation/run.sh \
  --candidate compressed-chains/02_SYS-CUMULATIVE/ref-answer/customer-system
```

评测 B 时将候选路径改为 `compressed-chains/02_SYS-CUMULATIVE/B/customer-system`。

`evaluation/` 按用途保留 `config/`、`runtime/`、`tools/`、`review/`、`history/`、`fixtures/`，运行后按需生成 `evidence/`。旧 `code-eval/` 已移除；其源码切片摘要保留在 `evaluation/history/reference-slice.sha256`。`history/before-current-workorder-migration/` 是早期评测重建工具的输入，不是可随意删除的缓存。

`ref-answer/customer-system/reference-slice/` 是带来源记录的历史源码切片，当前清理保留它。产品源码、切片和下一节点 B 有继承关系，不能只在 SYS 删除。该 reference 是累计的分阶段实现；评测通过范围和未实现边界以当前运行证据及 `ref-answer/WORK-ORDER-COVERAGE.md` 为准，不代表完整产品认证。

权威规格、附录和 City 外部服务配置来自 `specification-first/episodes/C311-REF-SYS/`。它与本累计节点是两套独立包，不能合并或混用候选。原始需求文档已归入 `authoring/`，当前交付要求以 `R/work-order.md` 及其权威来源为准。
