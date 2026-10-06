# 07–09 独立核查（2026-10-06）

只读核查，未修改产品或评测器，未运行Docker。主workorder覆盖统计由当前源文件独立盘点及当前case递归引用重算，未采用旧ledger。SKIPPED/NOT_EVALUATED均不计PASS。

| 节点 | 主来源入图 | 主来源直接case | 累计直接case | 当前版本完整ref | 当前新增断言 |
|---|---:|---:|---:|---:|---:|
| 07_RPT-CUMULATIVE | 89/89=100.0% | 70/89=78.65% | 1619/1802=89.84% | 3464/3474=99.71% | 61/71=85.92% |
| 08_WEB-CUMULATIVE | 98/98=100.0% | 81/98=82.65% | 1700/1900=89.47% | 3578/3597=99.47% | 114/123=92.68% |
| 09_C311-CUMULATIVE | 39/39=100.0% | 23/39=58.97% | 1723/1939=88.86% | 无当前版本全量证据 | 19/19=100.0% |

## 07_RPT-CUMULATIVE

当前直接case未关联定位点：1.1, 1.2, 1.3, 10.1, 10.2, 10.3, 10.4, 10.5, 2.1, 2.10, 2.11, 2.12, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.9。这不等于产品没有实现，但不能计直接测试覆盖。
当前完整证据：compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173607-82716-110595772-candidate。最新同bundle证据：compressed-chains/07_RPT-CUMULATIVE/evaluation/evidence/20261004173607-82716-110595772-candidate。
当前episode无实体annex文件；未将主workorder门禁冒称全部附属契约覆盖。
当前产品树与下一节点B一致：True；当前及历史lineage内容pin均核对。旧Path组件排序与新relative-path排序hash不同，是算法差异。运行收据只记录candidate路径/成功build，没有不可变产品源码/镜像hash，build-provenance为not_observed；单列此证据限制。
执行指纹：当前83pins全部核查，漂移0；run bundle匹配True、case/projection/policy匹配分别True/True/True。

## 08_WEB-CUMULATIVE

当前直接case未关联定位点：1.1, 1.2, 1.3, 10.1, 10.4, 10.5, 2.1, 2.10, 2.11, 2.12, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.9。这不等于产品没有实现，但不能计直接测试覆盖。
当前完整证据：compressed-chains/08_WEB-CUMULATIVE/evaluation/evidence/20261005023249-97072-2958930790-candidate。最新同bundle证据：compressed-chains/08_WEB-CUMULATIVE/evaluation/evidence/20261005032154-43429-2340420847-candidate。
当前episode无实体annex文件；未将主workorder门禁冒称全部附属契约覆盖。
当前产品树与下一节点B一致：True；当前及历史lineage内容pin均核对。旧Path组件排序与新relative-path排序hash不同，是算法差异。运行收据只记录candidate路径/成功build，没有不可变产品源码/镜像hash，build-provenance为not_observed；单列此证据限制。
执行指纹：当前85pins全部核查，漂移0；run bundle匹配True、case/projection/policy匹配分别True/True/True。

## 09_C311-CUMULATIVE

当前直接case未关联定位点：1.1, 1.2, 1.3, 2.1, 2.10, 2.12, 2.2, 2.3, 2.4, 2.5, 3.3, 6.1, 6.2, 6.3, 6.4, 6.5。这不等于产品没有实现，但不能计直接测试覆盖。
当前完整证据：缺失。最新同bundle证据：compressed-chains/09_C311-CUMULATIVE/evaluation/evidence/20261005065524-89519-50494725-candidate。
历史全量为{'PASS': 3589, 'FAIL': 5, 'SKIPPED': 22}，99.25%；bundle不匹配当前定义，不能移植为当前完整分数。
附录 specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md 独立476定位点，显式入图0，显式断言引用0。主3.2引用附录及hash绑定不构成逐条覆盖；存在执行场景但缺精确来源追踪。
当前产品树与下一节点B一致：True；当前及历史lineage内容pin均核对。旧Path组件排序与新relative-path排序hash不同，是算法差异。运行收据只记录candidate路径/成功build，没有不可变产品源码/镜像hash，build-provenance为not_observed；单列此证据限制。
执行指纹：当前91pins全部核查，漂移0；run bundle匹配True、case/projection/policy匹配分别True/True/True。

完整语义覆盖均未认证。07/08累计通过率超过95%，但新增范围分别仍低于95%；09最新新增为100%，没有该版本全量证据。严格要求每节点主及累计直接case覆盖均≥95%时，当前三节点均不能整体通过；详见JSON逐来源缺口、非PASS断言及冻结核查。
