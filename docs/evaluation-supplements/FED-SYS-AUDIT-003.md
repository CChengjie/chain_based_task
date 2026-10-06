# FED-SYS-AUDIT-003：真实变更快照与请求因果关联

补充对象：SYS work order（06 evaluation/runtime/foundation/R/work-order.md）的15.1、15.2、15.3、15.4、15.5、15.6及18.4、18.5、18.10；关联DAG case `cov90-sys-audit-shape`、`cov90-sys-bridge-audit-shape-pagination`、`cov90-sys-bridge-audit-publication-evidence`、`cov90-sys-bridge-export-audit-evidence`。

同步SYS HTTP handler在写入audit前取得该请求middleware实际生成或验证的X-Request-Id。保存entity_type、source_channel与请求correlation_id，不使用固定值，不在导出时给旧事件编造因果关系。Publication、profile与identity配置变更保存变更前/后的真实快照。集成credential轮换只审计rotation_version与credential_configured指标，禁止保存凭据或摘要。

Audit外部投影使用已存在的opaque账户ID；内部actor索引保持原值，不改变权限范围判断。未记录账户ID的旧事件维持原有fallback，未生成假的身份。CSV沿用同一事件ID和同一before/after快照。

FED-SYS-AUDIT-003-A：密码、PasswordHash、secret、credential/hash、session/link token、mail text/html body和attachment body在任意嵌套深度排除。公开branding/content/help的EN/ES/VI文本是公开字段，保留真实publication快照。判断：Invariant。

FED-SYS-AUDIT-003-B：导致实际publication事务失败时，返回503且回滚业务状态、audit和Domain Event Log，不得报告成功。判断：Exact（参考实现补充错误码）+ Relational。其他业务实现可采用自身合法错误契约，不据此伪称work order原文固定503。

回归验证：真实GET/PATCH/publish/audit-read/CSV链路验证before/after、opaque actor及middleware生成request ID；保存失败通过真实文件存储错误验证状态/audit/domain回滚；嵌套秘密与body排除验证。

范围：该补丁覆盖同步SYS handler和DATA必需export-read的真实请求metadata，不伪造旧事件缺失的correlation或before/after。其他CMP、AUT及异步后台事件的审计缺口需要各自补实际调用上下文和快照；不能宣称全系统审计要求已完整满足。
