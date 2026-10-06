# RPT-PAGED-OBSERVATION-010

补充07 RPT R/work-order.md 3.3–3.6、6.4–6.7，对应late-rpt-audit-*过滤/角色/shape/family，以及late-rpt-integration-*的ID关系。公开DATA annex账户ID为account_id，审计ID为event_id；case binding以item_id_field显式指定，保留实际字段并映射canonical id。断言仍比较真实且唯一的非空标识，不改变期望值或membership关系。

声明full_pagination的audit GET实际逐页请求到null cursor后才发布聚合；20页/2000行/60秒上限、每页4MiB和10秒单请求；重复ID/cursor、后页非200、预算耗尽均拒绝部分PASS。证据仅保留HTTP状态、去query路径与每页响应摘要，绝不保存令牌或Cookie。真实HTTP回归验证两页完整聚合、重复拒绝、后页503拒绝，不将回归代替产品评分。
