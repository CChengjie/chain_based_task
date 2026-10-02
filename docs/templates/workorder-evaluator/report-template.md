# NODE-ID evaluator 当前核查结果

这是当前运行汇总；历史结果另存 run ID。填入实际结果，不能根据 registry 声明填通过。

## 绑定与审查

- Task 包与适用范围：
- run ID / 时间 / 候选 revision：
- 当前/继承 source、annex、registry、DAG、evaluator、fixture SHA256：
- inventory 独立审核与 assertion 完整性审核：
- 实际执行环境、入口、预算、恢复与清理结果：

## 覆盖与结果（分母必须写清）

| 指标 | 分子 / 分母 | 证据与限制 |
| --- | --- | --- |
| source 入图 | | 编号、未编号、子条款、独立表行、annex 是否均审核 |
| 完整覆盖声明 | | 旧tested仅为声明 |
| 已审核必需断言覆盖 | | 缺 assertion-level 数据时写未核实，不冒充完整覆盖 |
| partial | | 已测与未测条件分别列明 |
| fixture/observation 阻塞 | | 所需能力与下一动作 |
| context/排除项 | | 逐项说明，另列全量/适用分母 |
| reference case/assertion | | pass、fail、blocked、not_run 分开 |
| B/negative 判别 | | 失败对应具体故障；已有能力标不具辨别力 |

## 失败与缺口

| requirement / assertion / case | 观察 | 分类与证据 | 下一动作 |
| --- | --- | --- | --- |

case 中途失败的后续断言记 not_run；不把该 case 关联的所有条款统统计为产品失败。前置夹具与恢复失败另行记录。

## 当前产物

绑定 inventory、assertion review、DAG、case 清单、补充索引、实际报告及负向证据。报告版本必须与当前定义一致；被拒绝的旧报告另存历史并标明原因。
