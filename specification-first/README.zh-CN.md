# Specification-first 候选包

## 中文

本目录提供按 specification-first 方式组织的自包含 episode，并与 `compressed-chains/` 并存。链表决定任务划分；`compressed-chains/project-contract/` 是作者侧长期规格，不交给实现方。每个 episode 将当前交付需要的内容写入候选方可读的 B、R、runtime 与 annexes，并在 authoring 记录中保留来源、取舍、冻结状态和参考答案关系。

当前暂定参考边界到 CMP record-composition exemplar 为止。这些 episode 和参考答案用于审阅规格方法，不决定任务划分；任务划分仍以负责该工作的标注者维护的链表为准。每个 task commit 均自包含，不要求另行检出其他 task commit：

- `C311-REF-FND`：FND-01..05 的单一 product-greenfield episode；
- `C311-REF-SYS`：SYS-01..05 的单一人员、访问与管理 episode；
- `C311-REF-DATA`：DATA-01..04 的单一数据服务与 API gateway episode；
- `C311-REF-CMP`：暂定的 records composition episode，包括 namespace、module、record、permission、page、chart、attachment、comment 与 Compose interface。

CMP 是当前最后一个具备物化前置仓库、候选规格、作者清单和规格相符参考答案的暂定 episode。其存在不代表改变或完成 chain table 中由任务划分标注者维护的 CMP 分配；CMP 之后的 episode 不在当前暂定参考边界内。

每个 episode 的候选输入只有：

```text
B/                 供给的仓库状态及其描述
R/                 当前交付工作指令
runtime/           运行环境值和 City 自有服务
annexes/           当前交付引用的规范附件
```

`authoring/` 和 `ref-answer/` 只供 benchmark 作者使用，不交给实现方。参考答案是规格相符性见证，不要求完整重建开发参考仓库。评测脚本、评分、隐藏检查和评测运行记录由评测负责人管理，本目录没有修改它们。

作者侧的 B/R 设计说明和条款引用规则位于 `authoring/`。各 episode 的具体边界、推迟项目和构造决定位于相应的 `authoring/task-record.md`。

## English

This directory contains self-contained specification-first episodes alongside `compressed-chains/`. The chain tables control task allocation. The durable contracts in `compressed-chains/project-contract/` are author-side construction sources and are not supplied to implementers. Each episode presents the material needed for that delivery through candidate-facing B, R, runtime, and annex files, while its authoring record preserves provenance, dispositions, freeze state, and reference-answer correspondence.

The present provisional reference cut ends at the CMP record-composition exemplar. These episodes and reference answers support review of the specification method; they do not decide task separation, which remains controlled by the chain tables maintained by the responsible annotator. Each task commit is self-contained and does not require another task commit to be checked out:

- `C311-REF-FND`: one product-greenfield episode consolidating FND-01..05;
- `C311-REF-SYS`: one people, access, and administration episode consolidating SYS-01..05; and
- `C311-REF-DATA`: one data-services and API-gateway episode consolidating DATA-01..04; and
- `C311-REF-CMP`: a provisional record-composition episode covering namespaces, modules, records, permissions, pages, charts, attachments, comments, and the Compose interface.

CMP is the last provisional episode currently carrying a materialised predecessor, candidate contract, author manifest, and specification-conforming reference answer. Its presence neither changes nor claims completion of the CMP allocation maintained by the task-allocation annotator. Episodes after CMP remain outside this provisional reference cut.

Candidate input consists only of:

```text
B/                 supplied product state and its description
R/                 current delivery work order
runtime/           runtime values and City-operated services
annexes/           normative material used by this delivery
```

`authoring/` and `ref-answer/` are benchmark-author material and are excluded from candidate input. A reference answer is a conformance witness, not a requirement to reconstruct the development reference repository. Evaluation programs, scoring, hidden checks, and evaluator run records remain owned by the evaluation workstream and are not changed here.

The author-side B/R proposal and citation convention are in `authoring/`. Episode-specific boundaries, deferrals, and construction decisions are in each episode's `authoring/task-record.md`.
