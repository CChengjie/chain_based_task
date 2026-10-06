# FED-SYS-ROLE-AUDIT-FILTER-004：匿名角色管理及累计 audit filter 兼容

补充文件：SYS累计work order（06 evaluation/runtime/foundation/R/work-order.md）8.2–8.4、15.12–15.16；AUT累计work order 2.17；DAG case `aut-expanded-anonymous-role-grant`、`cov90-sys-audit-shape`、`cov90-sys-audit-filters`、`cov90-sys-bridge-audit-shape-pagination`。

实际产品漏洞：继承的roles/grant在没有有效身份时，以staff@example.test/workflow_designer为特例直接授权并返回200。匿名case无cookie/session，运行器也无默认cookie jar，因此失败不是匿名fixture误携带已登录身份。删除特例，匿名与身份伪造均返回401且无角色变化。真实bootstrap fixture已经通过canonical登录、真实cookie及CSRF执行管理员授权，不能靠匿名权限后门准备测试。

FED-SYS-ROLE-AUDIT-FILTER-004-A：具备角色管理权限的真实会话可授权；X-Session同样要求CSRF，缺失CSRF拒绝401，正确CSRF可授权。独立fresh空jar在另一个client登录后仍匿名。判断：Exact + Relational。

实际兼容缺口：DATA通用audit list只解析filter=field:op:value，忽略了继承SYS测试与既有公开接口使用的entity_type、event_type、actor_id、from/to。保留SYS named filters，将其转为同一DATA typed parser的等值和UTC闭区间条件，与显式DATA filters按AND组合；分页快照仍绑定完整有效query与session/scope。不要用先过滤临时数组绕过parser、分页或权限。

FED-SYS-ROLE-AUDIT-FILTER-004-B：named filter单值且非空；多值、空值、无效timestamp返回422，不能忽略过滤条件。原文要求filters但没有固定所有错误细则，422为参考实现选定边界。判断：Invariant + Alternative（合法错误响应范围），参考实现回归Exact。

FED-SYS-ROLE-AUDIT-FILTER-004-C：空结果必须items[]、next_page_token:null、total_count:0；filter边界包含from/to对应瞬间，query变更不得复用其他filter的page token。判断：Exact + Relational。

独立/tmp副本真实HTTP授权回归和audit命名/typed组合、empty、invalid、pagination、query replay回归通过。主产品在完整evaluation冻结期间未修改；合入和全量分数由根任务另行记录。
