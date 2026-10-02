# SYS-EVAL-003：隔离City服务与运行观测补充索引

补充来源：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 2026.2；继承FND和后续AUT的文件仅作为已注明的夹具来源。
本索引只描述评测准备与观测预算，不修改原work order。

| 唯一索引 | work order locator / DAG节点 | 夹具与判断 |
| --- | --- | --- |
| SYS-EVAL-003-PORTS | 3.4、3.5、21.1、21.2 / SYS-WO-3-4、SYS-WO-3-5、SYS-WO-21-1、SYS-WO-21-2 | 使用SYS runtime/city-services.yml、realm、compose.env和mail证书。每次分配独立网络、动态host端口，将OIDC redirect URI与SAML ACS中的原18080改为本次APP_BASE_URL。issuer/metadata同步本次端口；保留identity.city.example语义，通过测试客户端连接映射到localhost。无系统hosts修改。 |
| SYS-EVAL-003-SAML | 11.3、11.9、11.10、11.11、11.13、11.14、11.15、11.16、11.21 / SYS-WO-11-3、SYS-WO-11-9、SYS-WO-11-10、SYS-WO-11-11、SYS-WO-11-13、SYS-WO-11-14、SYS-WO-11-15、SYS-WO-11-16、SYS-WO-11-21 | 临时realm复制federated.agent权限属性为独立saml.agent/唯一邮箱，避免OIDC绑定影响SAML测试。真实Keycloak签名后POST；修改签名覆盖的NameID不重签验证拒绝。未宣称覆盖所有缺属性、audience、issuer、过期矩阵。 |
| SYS-EVAL-003-MAIL | 10.12、10.21、10.25、16.23、16.26、16.27 / SYS-WO-10-12、SYS-WO-10-21、SYS-WO-10-25、SYS-WO-16-23、SYS-WO-16-26、SYS-WO-16-27 | Mailpit观察收件人、实际消息、reset link、成功/故障后终态。收件观察预算20秒，outage终态预算30秒；预算是runner停止条件，不是新增产品响应时限。缺消息或超预算记录本次失败，精确retry间隔仍partial。 |
| SYS-EVAL-003-PERSISTENCE | 19.9、19.10 / SYS-WO-19-9、SYS-WO-19-10 | 隔离候选连续重启与force-recreate，检查变更密码、资料、账号ID、draft/published和help不变；finally恢复测试密码。当前未调用未规定的手工provisioning接口，不能声明覆盖所有重复provisioning路径。 |
| SYS-EVAL-003-FUTURE | 2.3 / SYS-WO-2-3 | 选取C311-REF-AUT/R/work-order.md的workflow输入，注入malformed URL/空secret，SYS需仍可启动。仅验证列举输入，未来配置全集未在SYS枚举，保留partial。 |

`SYS-EVAL-003-CONSTITUENT` 对应11.6/11.12与`SYS-WO-11-6`/`SYS-WO-11-12`：原realm resident的空department/district属性被Keycloak mapper省略，不能当成满足全部required claims的正向数据。临时复制为独立oidc.resident，保留constituent role，补存在的department/district claims；应用须忽略这些staff scope。该变化是正向fixture构造，不把这些scope声明成居民业务权限，也不把原夹具缺claim误报成产品缺陷。

候选源码不因测试修改。各case使用的外部服务均为本次隔离项目，清理不涉及其他正在运行的实验。
