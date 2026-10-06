# FED-SYS-SESSION-CLOCK-035

补充对象：06_FED-CUMULATIVE 的继承 SYS work order 9.9–9.10；FED 会话持续性要求。对应 evaluator case / DAG assertion：late-fed-session-idle / late-fed-session-idle.outcome、late-fed-session-absolute / late-fed-session-absolute.outcome。late-fed-session-idp-logout 的实际 IdP 协议实现与观测另见 FED-OIDC-BACKCHANNEL-LOGOUT-037，不使用本地退出代替。

## 产品时钟边界

默认部署保持真实墙钟。只有提供受信任 BENCHMARK_NOW 启动值且经真实 OIDC/SAML 验证创建的联邦会话进入受控时钟。启动值按 state 一次固定，进程存活期间仅叠加 Go 单调 elapsed；不读取不断改变的工作流时钟。JWT exp/iat、state/nonce、pending link、SAML 签名与声明有效性仍用真实墙钟。

会话 token 的时钟域标记以 SHA-256 键持久化，并保存独立 high-water。受控会话跨重启保留同一时钟域；回滚或者切回 host clock 均失效关闭。控制时钟检查先于账号或 identity binding 写入。原本本地会话仍使用原时钟。

## 验证与覆盖限制

Go 真实签名登录测试覆盖启动值固定、1799/1801秒 idle、持续活动至8h前后、回滚与时钟域变化；针对性 race suite PASS，完整 cmd/app suite PASS。

独立 Docker 验证通过真实 City Keycloak Code+PKCE 登录，持久化真实会话；仅重建应用推进启动时钟而保留 PostgreSQL，读取实际公开 account/profile HTTP 响应。观察点使用 Docker StartedAt 与固定启动值独立计算，保留正负观察裕量；不把名义推进秒数等同实际 elapsed。

当前 late evaluator 名义480×60秒推进无法直接用于容器重建，因为真实启动耗时也计入绝对生命期。新版绑定改为真实部署推进与独立时钟观察，保持每次活动间隔低于30分钟、绝对期限前后验证。不得将单测命令 PASS 或本文件存在当作产品通过证据。

## 最终独立部署证据

候选源摘要（cmd/app/*.go、go.mod/go.sum、Dockerfile、compose文件）：`f8c10a77e7d64dc099c387e514faf1542d2e18f4f588d4407f6acb3fe3959342`。

35个真实公开API步骤全部通过：idle正例的独立时间范围1788.744–1790.405秒，HTTP200；负例1805.121–1805.752秒，HTTP401。连续活动的absolute正例28699.751–28700.364秒，HTTP200；负例28900.104–28900.684秒，HTTP401。最后负例距上次活动范围200.100–200.573秒，低于30分钟，排除了idle过期导致的假绝对期限通过。

上下界以应用Docker StartedAt和真实readyz响应时间夹住进程启动锚点；每个登录/请求以请求前下界与请求后上界夹住真实时刻。driver对before断言上界未越阈值，对after断言下界已越阈值，同时连续活动间隔上界<30分钟。保存原公开HTTP status，不能以编译/命令成功代替assertion。

独立部署driver可复用到当前候选：`python3 evaluation/runtime/late/fed_rpt/session_driver.py --candidate PATH --output EVIDENCE.json`。需要同一评测包中真实identity_driver与SYS City fixture；启动secret从实际导入的realm获取。它单独构建该候选，保留真实PostgreSQL，重建自己拥有的应用容器，不操作父评测部署。输出绑定候选源SHA256；不同候选不得复用上轮收据。清理限定精确sys-pilot project/network，所有清理操作设上限。

本补充验证30分钟/8小时阈值两侧，保留观察裕量；不声称精确验证1799秒或者1801秒。原exact边界case如仍要求这些观察点，应保留原结果或增加对应精确可观察夹具，不能静默把数值替换。

## late case 运行绑定与预算

`fed_session` operation 使用 `owned-deployment-session-clock`，每次 case 新建私有临时输出文件，启动独立进程重新构建本次candidate和真实provider。`--boundary idle` 执行2个真实HTTP观察；`--boundary absolute` 执行31次连续活动及before/after共33个观察。probe校验候选SHA256、实际边界、全部HTTP结果、实际时钟区间、PG未替换和清理结果，再保存本轮证据；不读取历史缓存。

单driver观察总预算270秒，公开readyz60秒，正常实测远低于此预算；外层进程360秒时先发送进程组SIGTERM，给予95秒有界清理机会，仍失败再终止。native case总预算480秒涵盖观察和清理；SIGTERM进入finally，逐项清理应用45秒、City fixture30秒、私有网络15秒。不增加原480次名义时钟循环。

关联当前workorder明确引用：06_FED-CUMULATIVE/R/work-order.md 3.12、3.12(a)、3.12(b)，继承SYS会话9.9–9.10。评测原assertion matcher不变。Supplement035只将30分钟/8小时真实边界两侧的观察方法、独立部署入口和预算补充到明确节点。

最终原生probe验证：late-fed-session-idle.outcome PASS（2步），late-fed-session-absolute.outcome PASS（33步）。另在真实已ready的独立部署上发送SIGTERM，得到产品验证FAIL且应用、provider容器和私有网络均已清理；失败不会伪装为PASS。


## 启动阶段中断与部分部署清理

SIGTERM 使用专用 `OwnedSessionInterrupted(BaseException)`，避免 provider/app readiness 中普通 `except Exception` 吞掉中断。driver 外层显式记录 FAIL 后 finally 清理。仅在 driver 进程临时包装已有 City fixture 启动，启动前登记准确 project/network/env，并在自有 compose up 之前登记 fixture_root；即使原 launch 尚未返回，也能清理部分 provider 或 application 部署。未修改通用 foundation 文件。

真实故障验证分别在独立 provider、application 容器运行后、readyz 尚未返回时暂停对应自有容器，再向 driver 发送 SIGTERM。provider readiness 阶段清理用时 3.561 秒，application readiness 阶段 1.483 秒，两轮验证结果均保持 FAIL，应用/provider 容器和私有网络均确认不存在，低于 95 秒清理宽限。网络已被旧 helper 清理时按实际 not-found 识别幂等清理，不把其他 Docker 错误当作成功；该额外检查最多 3 秒。
