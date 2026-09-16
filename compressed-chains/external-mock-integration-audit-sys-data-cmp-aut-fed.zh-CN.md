# SYS、DATA、CMP、AUT、FED 与 external-customer-mock 对接审计

审计范围：五条累计链的 `ref-answer/customer-system`、各链 Playwright/API 验证脚本、`reference-slice/docker-compose.yml`，以及 `external-customer-mock/cmd/mock/main.go` 的公开契约。

## 结论摘要

| 链 | 内部 staged 场景 | external-customer-mock 真实对接 | 判定 |
|---|---|---|---|
| SYS | 部分可运行（认证、角色、设置、附件等固定路由） | 未发现 HTTP 客户端调用；identity/mail/map/calendar 等均未消费 | 部分满足，外部对接缺失 |
| DATA | 验证脚本实际 1/3 通过 | 导出/分派为固定响应，未调用 mock | 不满足；脚本有失败 |
| CMP | 验证脚本 4/4 通过 | service-request/custom-field 适配器，无 object/map/mail/workflow 调用 | 部分满足，外部对接缺失 |
| AUT | 验证脚本 6/6 通过 | 工作流为进程内 map；无 workflow OAuth/mail 调用 | 部分满足，外部副作用缺失 |
| FED | B/ref healthz 均通过 | generic federation 无源条款；identity 仍是固定配置，无 IdP 调用 | 运行通过但不构成外部对接证据 |

## 共同证据

对五个 `ref-answer/customer-system/cmd/app` 执行关键词审计，未找到 `CIVICWORKS_BASE_URL`、`MAP_BASE_URL`、`MAIL_API_BASE_URL`、`OIDC_ISSUER_URL`、`WORKFLOW_API_BASE_URL` 的读取或 HTTP 客户端调用。各链 compose 仅注入环境变量，且未声明 `external-customer-mock` service/network/dependency；默认地址为 `*.example.invalid`。Mock 公开边界集中在 `external-customer-mock/cmd/mock/main.go:156-200`。

因此，固定 JSON、healthz、404 增量边界只能证明 staged adapter 的本地行为，不能证明 CRM 已消费外部 fixture，也不能证明 HMAC、重试、token、邮件捕获或持久化副作用。

## 分链核验

### SYS

需求源条款覆盖 SYS-01 至 SYS-05 的认证/RBAC、联邦登录、品牌本地化、审计/提醒/邮件、附件/报表。实现暴露本地路由，例如 `SYS-CUMULATIVE/ref-answer/customer-system/cmd/app/07_sys02.go:12-79` 的 login/session/logout、固定 federation config、硬编码 SCIM token；没有 OIDC/SAML 重定向、discovery、token exchange 或 identity fixture 请求。SMTP 检查和 actionlog 也只是本地 staged handler。SYS 没有独立 `run-playwright.mjs`，`run-unified.sh` 委托旧 C311 runner，未形成外部副作用证据。

应补：identity fixture 驱动的 OIDC/SAML 成功/失败和 claim/link 流程；mail fixture 的 reset/notification/retry 捕获；calendar/object/map 等仅在需求适用时接入，并在产品请求、fixture 控制面、持久化状态三层分别记录。

### DATA

代码 `DATA-CUMULATIVE/ref-answer/customer-system/cmd/app/11_data.go:11-20` 声称提供 export 与 CivicWorks assign，但 assign 仅返回 `WO-` + request_id 的固定 201，不发送 `/api/v1/work-orders` 请求；没有幂等键、完整 work-order schema、状态/回调处理。

实际运行 `node evaluation/run-playwright.mjs`：

| 用例 | 预期 | 实际 | 结果 |
|---|---:|---:|---|
| DATA-B-01 export | 404 | 404 | PASS |
| DATA-R-01 export 无授权 | 401 | 404 | FAIL |
| DATA-R-02 CivicWorks assign | 201 | 404 | FAIL |

该结果还暴露了脚本、路由注册或构建产物不一致：源码存在路由，但运行的 ref-answer 未注册。必须先修复可重复构建/脚本路径，再接入 Mock 并验证 401/201、幂等、冲突、状态和 callback。

### CMP

`node evaluation/run-playwright.mjs` 为 4/4 PASS（B 404；ref 422、201、200），但仅覆盖内部 service-request/custom-fields 简化响应。没有对 `object` 附件存储、`map` 地理编码、`mail` 重试捕获或 workflow fixture 的调用。CMP 的 `playwright.md` 要求的附件 MIME/大小、地图失败保留表单、邮件终态和工作流执行因此均未被外部 Mock 证实。README 已将接口定位为 staged adapter，不能作为最终 UI/外部集成证据。

### AUT

`node evaluation/run-playwright.mjs` 为 6/6 PASS，验证 inactive→409、activate→200、trigger→executed、reminder→201。但 `12_aut.go` 使用进程内全局 `workflows` map，未持久化执行历史；没有调用 `WORKFLOW_API_BASE_URL` 的 token/action，也没有调用 `MAIL_API_BASE_URL` 验证 1s/5s 重试、永久 4xx 停止或捕获唯一消息。UI 只是本地工作流壳。应增加可观测的 OAuth fixture 请求和 mail fixture delivery 记录，并验证重启后历史保留。

### FED

FED Playwright 仅检查 B/ref 的 `/healthz`，两者均 PASS；其 source-clauses 明确 generic federation node/sync/discovery 无直接 City311 条款，故不应为未定义 federation 行为打分。若把身份联邦纳入外部要求，`SYS-CUMULATIVE/ref-answer/customer-system/cmd/app/07_sys02.go` 的固定 federation config 仍不够。`FED .../cmd/app/10_ops.go:33-40` 的 recovery callback 只比较字符串 `Signature == "valid"`，不是 CivicWorks HMAC，也未接收 Mock event body/signature。

## 需求对接判定规则

只有同时具备以下证据才可判定“满足 external-customer-mock 对接”：

1. 产品请求实际发送到 Mock 的公开 consumer endpoint，并使用运行时 URL/token/run-id；
2. Mock 返回值改变产品可观察状态（页面/API/审计/通知），而非产品自己返回固定 JSON；
3. 通过 Mock evaluator-only 控制面注入成功、失败、重试和 reset，并在报告中记录控制面结果；
4. 重启/幂等/权限场景可重复，且不依赖源码或数据库内部表作为唯一 oracle。

当前五链均未满足完整四项；DATA 还存在可执行脚本与路由不一致的直接失败。

## 建议修复优先级

P0：修复 DATA ref-answer 路由/构建不一致；所有链 compose 增加可配置 Mock URL（本地默认可达，而非 `example.invalid`）。

P1：实现按需求适用的 HTTP client（DATA→CivicWorks；CMP→map/object/mail；AUT→workflow/mail；SYS→identity/mail/calendar/object；FED→identity），并记录请求相关 ID。

P1：为每条链增加针对 Mock evaluator 控制面的 Playwright/API 测试，验证错误、幂等、HMAC、重试和持久化。

P2：将“内部 adapter 通过”与“外部 fixture 对接通过”分列计分，避免健康检查或固定响应造成虚假 PASS。
