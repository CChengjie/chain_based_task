# FED-SYS-CONSTITUENT-RECOVERY-024

源要求：`06_FED-CUMULATIVE/evaluation/runtime/foundation/R/work-order.md` SYS §11.7（所有要求的签名 claims）、§11.12（constituent 仅 constituent 角色，不带 staff scope）、§11.22–11.24（真实 provider outage 的503及无session）。同样应用于05 AUT累计SYS夹具。

对应 DAG/case：`SYS-OIDC-CONSTITUENT`、`SYS-IDENTITY-OUTAGE`。诊断 `20261004082042-86124-109164874-candidate` 的 python-case105、106。

问题与修复：生成 `oidc.resident` 时仅填充department_codes/district_codes，未填充 city_roles。真实Keycloak不发布空用户属性，因此遗漏必须存在的roles claim；产品正确401。现在测试夹具保留签名actor_type=constituent，并明确供应service_agent/SANITATION/SOUTH签名claims；测试继续要求产品只投影constituent、空部门/地区且staff接口403，证明这些远端staff claims没有赋予权限。未放宽产品claim存在、签名或跨actor账户绑定校验。

provider启动过程中会短暂accept连接后关闭，HTTP库抛RemoteDisconnected/HTTPException或OSError。仅在已经执行真实stop/start的readiness恢复循环捕获它们重试；每次请求仍5秒截止，循环仍120秒预算，超时仍失败。故障期的503、匿名profile401、health200断言保持原样，不将断开连接记为产品成功。

维护文件：各节点 `evaluation/runtime/foundation/sys-body/runtime_fixture.py`、`external_cases.py`；新增 `evaluation/tools/test_sys_federation_fixture_recovery.py`。05的回归使用06已供应的真实City runtime assets，因为05的foundation目录未含City配置资产；测试的是05各自的生成/恢复代码。

验证：05、06各3项回归通过，包括生成realm必需claim来源及真实密码绑定、两种连接异常后实际readiness成功、持续断开必须超时失败。真实独立City Keycloak26 smoke通过：constituent真实签名callback200，唯一角色constituent，部门/地区为空；同时OIDC稳定账户/未验证邮箱拒绝、SAML签名显式绑定/replay/tamper拒绝仍通过。证据：`/tmp/fed-sys-keycloak-smoke/constituent-live-evidence.txt`。owned容器已清理。该smoke仅断言会话投影，staff接口403继续由完整evaluation检查；实际evaluation分数由主流程重跑提供。
