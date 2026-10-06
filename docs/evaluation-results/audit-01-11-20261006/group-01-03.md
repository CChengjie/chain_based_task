# 01–03 独立只读审查（2026-10-06）

严格口径：95% case关联率是实际断言直接引用当前主workorder定位点，不是父DAG关联或active子集分数；产品通过分母含FAIL/BLOCKED/SKIP/未执行，历史版本不混算。只读取现有证据、执行validate-only，未修改产品或评测定义，未启动Docker。

| 节点 | 当前主入图 | 累计主入图 | 当前直接case | 累计直接case | 当前完整ref >95 |
|---|---:|---:|---:|---:|---|
| 01_FND-CUMULATIVE | 150/178 (84.27%) | 150/178 (84.27%) | 0/178 (0.00%) | 0/178 (0.00%) | 未获可核验的同版本全量证据 |
| 02_SYS-CUMULATIVE | 360/417 (86.33%) | 510/595 (85.71%) | 0/417 (0.00%) | 0/595 (0.00%) | 未获可核验的同版本全量证据 |
| 03_DATA-CUMULATIVE | 282/282 (100.00%) | 877/877 (100.00%) | 269/282 (95.39%) | 809/877 (92.25%) | 未获可核验的同版本全量证据 |

01、02 的直接断言没有workorder_refs，严格直接关联率为0；其旧DAG/projected observable提供父合同映射，不能冒充逐条真实关联。更关键：旧FND/SYS hash与当前specification-first权威来源不同。validate-only通过的是旧包内部绑定。

03 新版主来源hash一致，累计条款全入图，本节点269/282=95.39%达到95，累计809/877=92.25%未达到95。所有节点的annex没有独立完整原子断言闭包证明，不能将主文件比例作为附约比例。JSON附约仅做叶子盘点，不伪装成规范条款分母。

01/02 ref-chain摘要所引用20261003 release原始证据目录不存在，无法核候选树、case/runtime/policy/source版本及重新统计逐断言PASS。SYS另一个83case历史报告使用specification-first/ref-answer，不能证明compressed候选。

03历史full为959PASS/35FAIL/11BLOCKED，严格历史通过率95.42%，但当前新增断言不在旧full中、候选树缺执行指纹，不能认证当前通过。当前可见新版21case诊断只有68PASS/12FAIL/24SKIP，严格所选率65.38%；另1410NOT_EVALUATED；CONFIG_ERROR聚合与缺夹具均保留。

partial/deferred真实缺口包括源码构建来源、Dockerfile独立启动、日志所有秘密类型、系统身份/邮件外部fixture、数据模型/事务完整闭包。有限测试通过不等于整个workorder符合。具体hash、未关联列表、状态及证据逐项保存在同名JSON。

树指纹复核：Path组件排序与relative_path字符串排序得到不同hash；按lineage字符串排序，01–03全部命中当前lineage pin。SYS/DATA先前不一致是排序算法差异，不能判定产品内容变更。当前候选hash匹配lineage仍不能替代缺失的当次完整运行证据。
