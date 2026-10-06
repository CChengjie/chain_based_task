# RPT-AUDIT-REPRESENTATION-008

补充文件：07 RPT R/work-order.md 3.2，DAG LATE-LATE-RPT-AUDIT-SHAPE / case late-rpt-audit-shape.outcome。workorder要求event type与变更前后值，但未固定profile事件必须叫update，或字段必须叫before/after。继承SYS真实profile事件叫account.profile.updated，字段before_values/after_values。

case使用真实fixture显式声明标准event_type及两个字段投影：仅支持before或before_values、after或after_values。仍要求目标entity匹配、事件名精确匹配、全部typed metadata、UTC时刻、before/after均存在且不相等；没有用任意事件或无变化值算PASS。旧fixture默认值保留兼容。不同实现的合法字段命名映射记录在真实binding，不能由产品回答自行宣称通过。
