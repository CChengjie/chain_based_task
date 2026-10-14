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

01 的当前独立验收入口（从 `evaluation/` 执行）：

```sh
bash ./run.sh --validate-only
bash ./run.sh --candidate ../ref-answer/customer-system
```

候选相对路径以运行命令的当前目录为基准。独立 candidate 验收不要求 B 或 `--release` 通过。

当前 DAG 保留 51 个验收义务；1.3、1.9、4.7 作为非强制条款保留在来源清单中。正式分数只聚合已认证的 active Contract；诊断分数反映本次适用断言的通过比例。partial/deferred 的断言也会运行，但其通过不能作为整个 Contract 已验证的证明。

`lib/fnd_*` 探针验证当前 Go/PostgreSQL 交付：受控 Docker 测试、真实构建、空库健康期限、数据库记录保持、在途请求退出和被动网络观察。它们不执行候选 shell 于宿主机，不以未知数据库布局、捕获权限不足或构建依赖不可用判定产品通过。具体观察范围与不足见对应运行的逐条验证记录。

修改评测输入后，使用 `python3 tools/finalize_config.py` 刷新绑定，再运行配置校验。`tools/calibrate_fnd.py` 保存生产 matcher 与临时产品错误变体的反例证据；`tools/verification_record.py` 将完整评测与校准证据整理为逐条记录。工具不会自动把节点升级为 active。
