# Specification-first 候选包

## 中文

本目录提供按 specification-first 方式组织的自包含 episode，并与 `compressed-chains/` 并存。链表决定任务划分；`compressed-chains/project-contract/` 是作者侧长期规格，不交给实现方。每个 episode 将当前交付需要的内容写入候选方可读的 B、R、runtime 与 annexes，并在 authoring 记录中保留来源、取舍、冻结状态和参考答案关系。

当前栈包含两个自包含 episode：

- `C311-REF-FND`：FND-01..05 的单一 product-greenfield episode；
- `C311-REF-SYS`：SYS-01..05 的单一人员、访问与管理 episode。

两者均包含物化起点、候选规格、作者记录和规格相符参考答案。它们用于审阅规格方法，不决定任务划分。

候选输入只有：

```text
B/                 供给的仓库状态及其描述
R/                 当前交付工作指令
runtime/           运行环境值
annexes/           当前交付引用的规范附件
```

`authoring/` 和 `ref-answer/` 只供 benchmark 作者使用，不交给实现方。参考答案是规格相符性见证，不要求完整重建开发参考仓库。评测脚本、评分、隐藏检查和评测运行记录由评测负责人管理，本目录没有修改它们。

作者侧的 B/R 设计说明和条款引用规则位于 `authoring/`。episode 的具体边界和构造决定位于其 `authoring/task-record.md`。

## English

This directory contains self-contained specification-first episodes alongside `compressed-chains/`. The chain tables control task allocation. Durable contracts under `compressed-chains/project-contract/` are author-side construction sources and are not supplied to implementers. Each episode presents its current delivery through candidate-facing B, R, runtime, and annex material, while authoring records preserve provenance, dispositions, freeze state, and reference-answer correspondence.

The current stack contains two self-contained episodes:

- `C311-REF-FND`: one product-greenfield episode consolidating FND-01..05; and
- `C311-REF-SYS`: one people, access, and administration episode consolidating SYS-01..05.

Both contain a materialised starting state, candidate contract, author records, and a specification-conforming reference answer. They support review of the specification method and do not decide task allocation.

Candidate input consists only of:

```text
B/                 supplied product state and its description
R/                 current delivery work order
runtime/           runtime values
annexes/           normative material used by this delivery
```

`authoring/` and `ref-answer/` are benchmark-author material and are excluded from candidate input. A reference answer is a conformance witness, not a requirement to reconstruct the development reference repository. Evaluation programs, scoring, hidden checks, and evaluator run records remain independently owned and are unchanged here.

The author-side B/R proposal and citation convention are in `authoring/`. Episode-specific boundaries and construction decisions are in its `authoring/task-record.md`.
