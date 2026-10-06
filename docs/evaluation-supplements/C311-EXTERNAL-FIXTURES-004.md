# C311-EXTERNAL-FIXTURES-004：真实外部服务及私有观察绑定

唯一索引：`C311-EXTERNAL-FIXTURES-004`。补充文件：`specification-first/episodes/C311-REF-C311/annexes/city311-delivery-contract.md`（sha256 `92a915ca521111f5d72997fbd61ac54b4757e9bdb13612c1bd9572a9c48c0175`）；主 workorder 的 3.1 引用该附件。

对应 evaluation DAG 节点：`LATE-LATE-09_C311-CUMULATIVE-SERVICE-REQUEST`、`LATE-LATE-09_C311-CUMULATIVE-ACCEPTED-SURFACES`、`LATE-LATE-09_C311-CUMULATIVE-CALLBACK`、`LATE-LATE-09_C311-CUMULATIVE-EXTERNAL-OBSERVATION`；分别关联 case `late-09_c311-cumulative-service-request`、`late-09_c311-cumulative-accepted-surfaces`、`late-09_c311-cumulative-callback`、`late-09_c311-cumulative-external-observation`。本补充说明如何取得现有判据需要的真实夹具，不将夹具准备行为算作通过，不声明该附件的全部条款已经闭包验证。

## 真实服务

`prepare_c311_mock.py` 在主评测 Compose 构建前，加入同一 owned project/network 的真实 `external-customer-mock` 服务。host port 动态绑定到 loopback，持久卷仅属于当前 project；主运行清理负责删除该 deployment。consumer token 和 webhook secret 发给应用，control token 只在私有 owned 工作目录及 mock 服务。公开记录各 mock Go 文件、Dockerfile、go.mod 的 SHA256，不能声称未纳入 evaluator 的 mock 源码已由 evaluator manifest 冻结。

附件 mapping 合同规定 POST `/internal/integrations/mapping/geocode`，三个 Buffalo 地址、四位精度及 `BENCHMARK_MAP`。旧 `/map/v1/geocode` 是历史 GET adapter，不能代替此合同。新增消费者路由只在收到实际请求时持久记录观察；未知地址、错误 token、受控 outage 返回明确错误分区。新增 control-only observations 不给应用授权。

CivicWorks 复用真实创建/按 source 查询及签名回调接口。`/__fixture/v1/c311/work-orders` 以数组列出实际持久 work orders，使原 case 能检查前后变化、恰好一个 source_case_id 和应用 durable counterpart；不改变历史 snapshot 形状。

Mail 必须复用真实 Mailpit SMTP STARTTLS、认证及原 durable mail machinery。旧 JSON `/mail/v1/messages` 不是 SMTP，不可据此给邮件合同记 PASS。

## 私有身份与业务资源

`provision_c311_profile.py` 通过真实 seed 登录拿 opaque session 和 CSRF，通过 owned Keycloak 的 client_credentials 取 `service_requests.write` / `crm.export` token，并调用真实 introspection 检查 active、client、audience、scope。不自签 provider JWT，不以管理员 session 冒充 bearer。已有供应 realm 的 `service_requests.write` scope 存在，但 records-office client 原来只挂了 `crm.export`；准备通过当前 owned Keycloak 的真实 administrator API 挂已有 optional scope，静态供应 realm 保持原样，provider administrator 凭证只在私有 context。

原 registry scope 默认只有 `crm.export`；真实管理员 grants API 的新增、鉴权、事务及测试见 `C311-CLIENT-GRANTS-006.md`（以该唯一索引文件为准）。夹具通过产品 API 修改当前隔离 client grants，不直接写产品 store，保留历史 seed。

accepted workflow/report 和 callback audit 是 session 保护的 staff API。原 probe 只允许 bearer，无法合法读取这些资源。增加 descriptor 的可选 `read_headers` 承载真实私有 session，保留原 ID、业务字段、重放、状态不变和 audit 不变判据；service-request 写入仍用真实 bearer。错误 session 和单独 bearer 不能因此获得 staff 权限。descriptor 原文及 token 不复制到公开证据，仅公开摘要和真实准备请求的 status/body hash。

准备在80秒预算内执行，单次 HTTP 最多10秒。每 case 独立生成真实 canonical request；callback 经真实 triage 和外部 assignment 后构造下一版本事件；不会通过 fixture 给应用直接灌成功状态。descriptor 执行前后 SHA256 一致性由 dispatcher 和 probe 双重检查。

## 暂不绑定的判据

mapping 查询产生 proposed point；当前没有规范明确的一次查询同时持久修改业务请求操作。把既有记录塞到 descriptor 并声称查询造成 durable effect 会伪造关系，因此 external-observation mapping 判据保持未验证。

SMTP 的实际异步投递与 Mailpit 消息元数据尚未绑定为该同步 snapshot case；虽然原生 SMTP 回归可验证，不能移作该 case 的通过。

named_outcomes 必须实际访问每个约定控制并检查返回 outcome。未提供完整规范 fault controls 时仍未验证，不以人工 outcome 名称冒充实际控制结果。

这些部分保留在全量分母，不由 preparation provenance、源码存在或单元测试推导正式评测 PASS。

## 本轮验证记录

2026-10-05 六个 current case 的独立诊断：`/tmp/c311-current-real-diag-v4/20261005043213-76743-2668918820-candidate`，19 个声明中 16 PASS、3 BLOCKED、0 FAIL，cleanup 0；正式总分为空，`full_evidence=false`，不能拼接成全量评测成绩。新增契约和原判据的具体差异审计见 `C311-DELIVERY-CONFIG-007`（最终审查索引）。

产品原生回归 4 项通过：真实 mapping consumer 与 unknown/outage 分区；CivicWorks payload 不含联系人内部信息、稳定 key 和一 effect；签名失败/旧 version/newer wrong prior-state/event ID 改内容不改变 record/audit、COMPLETED 路径 history；签名 bearer 单独不能读 staff workflow、错误 session 拒绝、真实 session 成功。mock 全部 Go tests 通过，新增 control-only order observation 验证 consumer 拒绝、wrong run 拒绝及实际持久记录排序。

该诊断没有证明全附件覆盖，三个未绑定的 external-observation 判据仍保留在声明分母。最终完整 ref/B 评测应另行运行并单独记账。
