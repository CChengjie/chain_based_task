# NODE-EVAL-LAYOUT-001：节点内部评测目录规范

2026-10-06 SYS 简化：累计节点使用根 README、B、R、ref-answer、evaluation、authoring、task.yaml。旧 `code-eval/` 入口和过时的 `MATERIALIZATION-BLOCKED.md` 已删除；历史需求原文和整理表归入 `authoring/`。旧切片摘要保存在 `evaluation/history/reference-slice.sha256`。当前 runtime、夹具、证据以及迁移重建所需的历史配置继续保留。详见 [SYS 目录说明](../compressed-chains/02_SYS-CUMULATIVE/README.md)。

每个节点维护自己的 evaluation，不合并到公共目录。适用于 compressed-chains 的 FND、SYS、DATA、CMP、AUT，以及 specification-first/episodes/C311-REF-SYS。

```text
原节点/
└── evaluation/
    ├── run.sh                 唯一运行入口
    ├── README.md
    ├── config/                case、契约、配置、路径索引
    ├── runtime/               执行模块与复用 bundle
    ├── tools/                 生成、刷新与自检
    ├── review/                覆盖清单、审查与迁移记录
    ├── history/               历史快照，内容原样保留
    ├── fixtures/              测试夹具（按需）
    └── evidence/              运行证据（按需）
```

现有 run.sh 保留在根目录；调整其输入文件和 helper 路径，节点 R、workorder、B 与 reference 项目位置不变。两个 SYS 包相互独立。

config/layout.json 的 paths 记录原文件名与新路径。共享生成和审查工具通过 tools/evaluation_layout.py 解析节点布局；未整理的旧节点仍采用原扁平路径。SYS workflow 使用 path_base=evaluation_root，所有字段路径相对于 evaluation 根目录。compressed SYS 没有 workflow 文件，不额外生成。

新增文件按上述用途归类，同时维护 layout 路径索引及配置中声明的 helper 哈希。生成新 case 后运行节点自己的 tools 刷新脚本；这只更新定义绑定，不能生成或冒充产品运行证据。

目录迁移的核验包括：六个包的入口配置验证、原有 evaluator 自检、共享 trace/workorder 审查、生成工具在临时副本中的重建。所有 case 与契约定义保持一致，历史快照逐文件校验一致。目录整理不代表重新认证旧 reference/B 的运行分数。

## 本次迁移验证（2026-10-03）

- compressed FND/SYS/DATA/CMP/AUT，以及 specification-first SYS：六个 run.sh --validate-only 均通过。
- SYS trace gate：19 项通过；FND 本地 calibration：63 项通过。
- DATA/CMP/AUT 原有解析、fixture 和聚合自检均通过；共享 trace 与 inheritance 自检通过；startup 路径自检 8 项通过。
- DATA/CMP/AUT 的 trace 对应检查均 valid；已有警告不作为本次目录迁移消除的覆盖问题。
- DATA/CMP/AUT 生成工具和 SYS ledger/DAG 构建工具在临时副本重建成功，无新增根目录扁平文件。
- 正式包的 cases、契约投影/DAG 和历史快照与迁移前定义一致。未进行完整 Docker 产品评测，旧执行结果保留其原有版本含义。

06_FED、07_RPT、08_WEB、09_C311、10_OPS已按同一布局新增评测包。旧46个说明和专项脚本按字节保存在各自 `history/legacy-before-workorder-pipeline/`，有SHA256清单；未将旧执行报告重命名为当前证据。新行为快照与DAG保留在本节点R目录，权威原文仍指向specification-first来源。新增adapter与夹具模板在节点runtime/late中；current-inventory、case-inventory、coverage-disposition和source-audit在review中。
