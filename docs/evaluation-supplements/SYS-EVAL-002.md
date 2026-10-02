# SYS-EVAL-002：接口表示与比较规则补充索引

来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md`，版本2026.2。
本文件补充观测方法，不新增业务字段、权限或固定错误码。语义适配必须显式说明；不能把reference恰好采用的字段名当成产品要求。

| 唯一索引 | work order locator / DAG节点 | 执行规则 / case |
| --- | --- | --- |
| SYS-EVAL-002-EMAIL | 6.10、12.8 / SYS-WO-6-10、SYS-WO-12-8 | 账号verified email接受`verified_email`或`email`表示；同一响应出现两者时必须一致。身份profile与联系人导出case比较真实邮箱值。 |
| SYS-EVAL-002-EMPTY-SCOPE | 7.5、8.7、19.1、19.3 / SYS-WO-7-5、SYS-WO-8-7、SYS-WO-19-1、SYS-WO-19-3 | 无可选district/department membership时允许null与[]归一为零成员；字段不能缺失，非空成员须与目录集合一致。SYS-OPS-SEED-ACCOUNTS、SYS-SEEDED-STAFF-PROJECTION。 |
| SYS-EVAL-002-MAIL-PROGRESS | 16.20、16.22 / SYS-WO-16-20、SYS-WO-16-22 | 幂等重放比较稳定delivery_id/key与消息数量。delivery_state和attempts可异步前进，不对两次HTTP响应作逐字全等。SYS-MAIL-IDEMPOTENCY、SYS-SMTP-OBSERVATION。 |
| SYS-EVAL-002-REPRESENTATION | 12.2、12.8、13.15、15.14 / SYS-WO-12-2、SYS-WO-12-8、SYS-WO-13-15、SYS-WO-15-14 | registry中未由规范固定的integration/configuration/list/history字段使用当前adapter。不同合法字段结构需提供等价adapter，不能据此推定业务违约。adapter限制保留partial，禁止以新增supplement强制reference形状。 |
| SYS-EVAL-002-CORRELATION | 15.2(g)、15.3 / SYS-WO-15-2-G、SYS-WO-15-3 | 发布审计case使用响应X-Request-Id对应审计correlation_id；header名称未由SYS固定，当前为观察adapter，不作为新增业务必须条件。before/after按实际发布状态比较。 |
| SYS-EVAL-002-REAUTH | 10.6、10.23 / SYS-WO-10-6、SYS-WO-10-23 | 未规定的错误/缺失当前密码拒绝码接受401/403/422，但必须拒绝变更、保持凭据和session状态。理由是拒绝已规定、该拒绝的具体状态码未固定。 |

`SYS-EVAL-002-FONT` 对应13.4与`SYS-WO-13-4`、SYS-BRANDING-FONT-MATRIX：三种合法字体直接从规范提取并验证可保存；非法字体的4xx拒绝且不修改draft作为补充负向边界。规范未明确该拒绝的具体状态码，因此不要求固定422。如果业务允许将未知字体归一为合法默认字体，应调整此补充边界并复核case，不能把这里的选择伪称为原文固定要求。

归一化仅消除字段顺序、集合顺序、无成员表示等无业务差异。跨请求应相同的actor/event/delivery标识必须相同，不能把标识统统忽略。规范固定的状态码、CSV header与排序仍严格检查。
