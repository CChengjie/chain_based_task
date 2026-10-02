# AUT-EVAL-001：累计 AUT 边界观察与覆盖口径

状态：测试观察程序；不新增业务规则。适用 `compressed-chains/05_AUT-CUMULATIVE`，customer-bound。
来源：`R/work-order.md` 2026.5。逐 case 的准确 locator、DAG contract、observable 和断言索引见该节点 `evaluation/expanded-case-inventory.json`。

## 观察程序

- 使用当前节点自己的 reference/B，保留同一个 `evaluation/run.sh`。每次部署的数据库、数据卷和会话均由 runner 隔离并清理。
- 条件运算选择10种 operator 各真、假两种输入；先创建，再以合法的空对象测试 schedule 条件。表达式使用 annex 已定义的字面量。条件结果既检查 `holds`，也检查 `would_run`；不因此宣称执行期表达式沙箱或预算已验证。
- `HTTP_CALL` 路径使用绝对外部URL、双斜线、父路径、query、fragment、反斜线和超1024字符。原文允许任意符合8.6的origin-local路径，因此不限制为 `/api/v1/actions` 前缀；不擅自把百分号编码规则作为规范。
- server-maintained 字段逐个以伪造值创建，要求服务器生成自己的标识、版本和状态。这仅覆盖创建输入忽略，更新输入忽略保留缺口。
- `page_size` 使用0、-1、101、小数、非数和合法边界1/100，覆盖两个列表。合法边界须检查响应items上限。过滤、稳定排序、连续页绑定和跨调用者作用域另列缺口。
- PATCH、activation、deactivation 测试缺失及过期 `If-Match`，精确沿用已接受的428/409与VERSION_CONFLICT契约。新case不会把reference忽略并发保护的行为写成合法期望。
- 无登录状态检查本交付所有新增受保护读写入口，要求401/UNAUTHENTICATED。跨角色403、跨记录范围及拒绝无修改仍需独立身份夹具，不把401测试算权限完整。
- 为run_as、record trigger引用、condition/action形态、expression禁用宿主能力、schedule表示增加负向创建。失败应422且VALIDATION_ERROR；尚未逐类要求错误code/pointer的case保留为partial。

## 不可混淆的指标

存在source locator与case连接 ≠ 该条款的所有断言完整 ≠ reference通过。多次HTTP成功也不能证明事务、持久调度、重试、OAuth缓存、撤权和外部副作用。

当前reference的 `12_aut.go` 是阶段性最小实现：缺少真实执行器、调度及OAuth调用，条件测试未实际求值，多种过滤/并发/validation没有实现。这些是产品缺口；新增契约测试保持原规范并允许reference失败。当前包未提供runtime及annex实体，外部调用、凭证轮换、in-flight恢复和历史不可变性继续显式记录缺失夹具/观察。

`baseline.json` 是预期身份和契约校准配置，不是本次运行结果。`historical-baseline.json`保留旧配置；当前标`pending_current_execution`。新增断言后旧报告不能继续作为当前证据。

## 引擎场景追加

`engine_cases.py`增加两个合法过去到期场景：condition false应产生SKIPPED记录；无条件HTTP_CALL遇到token endpoint refused connection应有执行记录并留下失败动作。主套件使用合法SCHEDULER_TICK_SECONDS=1、BENCHMARK_NOW=2026-09-23T00:00:00Z，`at=2020-01-01T00:00:00Z`明确过去到期。按13.8空BENCHMARK_NOW被当作absent，另有独立健康启动case；reference拒绝该合法输入须记录FAIL。固定业务时钟可能阻止retry时间推进，terminal-state观察不因此成为产品失败。

先观测唯一执行记录，然后读取字段、条件/动作结果，检查token请求不算HTTP target attempts、secret exclusion、重复tick不重复firing、禁止通过API修改历史以及重启前后同一历史表示。字段断言保存准确10.11表格定位点；后续case依赖前一场景产生的execution_id。

存在性断言失败是产品前置失败。后续缺execution_id以`BLOCKED_BY_PRODUCT_PRECONDITION`记录upstream assertion ID，不叫外部fixture缺失，也不把未读取的历史字段统算FAIL。terminal-state轮询最多15秒，未观测终态以`BLOCKED_BY_OBSERVATION_BUDGET`记录；15秒只限制评测资源，不构成新增产品完成SLA。

本场景不证明target真正收到OAuth token/envelope、不观察token endpoint实际尝试次数、不模拟INVALID_TOKEN/CLIENT/SCOPE、credential rotation或SMTP副作用，因此这些第11/12章细则仍未完整覆盖。

DATA8.4对尚未提供root的404要求，在当前累计链对`/api/compose`被CMP18.1、对`/api/automation`被AUT14.1覆盖；保留来源库存，移除相应旧404断言，分别由合法的served-root case承担。其他未交付root继续检查404。
