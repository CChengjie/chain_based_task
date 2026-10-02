# 节点评测目录

评测包保留在原节点的 `evaluation/` 中。从节点目录运行 `bash evaluation/run.sh`；原有参数保持有效。

| 目录 | 用途 |
| --- | --- |
| config/ | cases、契约/DAG、manifest、policy、baseline、workflow 和文件路径索引 |
| runtime/ | 执行代码、适配器及 foundation 复用包 |
| tools/ | case 生成、绑定刷新和本地自检工具 |
| review/ | 覆盖清单、补充关联、迁移与审查记录、原说明文档 |
| history/ | 历史配置快照，内部文件内容原样保留 |
| fixtures/ | 评测自有测试夹具 |
| evidence/ | 实际运行证据 |

分类目录按节点实际内容创建。`config/layout.json` 记录原根目录文件名与新路径。

本次整理不增加需求或改变 case 判断条件；历史证据不被改写为新版本通过证明。原详细说明位于 `review/previous-readme.md`，其中历史计数和运行结果应按原版本理解。
