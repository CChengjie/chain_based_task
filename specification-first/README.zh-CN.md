# Specification-first 候选包

本目录提供按 specification-first 方式组织的候选交付包。它与 `compressed-chains/` 并存：`compressed-chains/` 记录链条切分、累计 B/ref-answer 和评测材料；本目录只提供交给实现方的自包含 episode。

## 与 project-contract 的关系

`compressed-chains/project-contract/` 是作者侧的长期规格，不交给实现方。每个 episode 从合同中取出当前交付需要的部分，写成候选方可读的 B 与 R；条款对应关系记录在各 episode 的 `authoring/task-record.md`。

## 目录结构

```text
episodes/C311-REF-FND/
  B/                 供给的仓库状态与仍然生效的既有需求
  R/                 本次交付的工作指令
  runtime/           交付环境值
  annexes/           本次交付引用的附件
  authoring/         作者记录与清单，不交给实现方
```

候选输入只有 `B/`、`R/`、`runtime/` 和 `annexes/`。`authoring/` 与本仓库其余材料都不属于候选输入。

## C311-REF-FND

该 episode 把 FND-01..05 合并为一个节点：候选方从 product-greenfield 开始，一次交付源码构建的服务、组合式 PostgreSQL 部署、运行时配置与运维诊断、可重复迁移与供给、本地化公共帮助与词汇表，以及交付说明。范围依据 `compressed-chains/01_FND-CUMULATIVE/requirements-detail-table.md` 的 FND-01..05 划分。

本 PR 不包含该 episode 的参考答案和评测脚本。`compressed-chains/01_FND-CUMULATIVE/` 的 `B/`、`ref-answer/` 和 `evaluation/` 均未改动。
