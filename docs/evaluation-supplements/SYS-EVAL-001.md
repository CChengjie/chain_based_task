# SYS-EVAL-001：SYS evaluator 补充执行索引

本文件是 evaluator 的执行说明，不是对 City311 work order 的新增产品要求。
它只补充“如何观察和判定”以及“需要什么测试夹具”。每一项都必须同时引用
现行 `specification-first/episodes/C311-REF-SYS/R/work-order.md` 和对应的
Contract/DAG 节点；如果 work order 或 DAG 改变，必须重新核对本索引。

## 状态定义

- `planned`：work order 已经足够明确，应该新增可执行 case。
- `partial`：case 可以先实现，但当前 runtime 或观测工具只能验证一部分。
- `blocked_by_fixture`：要求本身明确，但缺少确定性的时钟、故障、网络或数据观测夹具。
- `static`：通过源码、Compose、交付说明或 annex 做确定性静态检查。

这些状态描述评测准备情况，不代表产品通过或失败。

## 需要补充执行方法的边界

| 索引 | work order 来源 | 对应 DAG/Contract 范围 | 补充的执行方法 | 状态 |
| --- | --- | --- | --- | --- |
| SYS-EVAL-001-TIME | 9.9-9.10, 10.15, 11.27, 17.9 | session/password/federation/attachment expiry nodes | 使用固定 UTC 时钟或可推进的测试时钟；记录签发时刻、到期前和到期后的请求结果。真实等待也可验证边界；当前未执行15分钟、30分钟或8小时等待，且没有可推进时钟，因此保留具体缺口。 | blocked_by_fixture |
| SYS-EVAL-001-FAULT | 4.5-4.6, 11.22-11.24, 16.23-16.32, 21.5-21.7 | dependency health, federation, mail and recovery nodes | 由 runtime compose 停止/恢复 PostgreSQL、mail、identity；记录服务状态、应用健康、请求结果和恢复时间。 | partial |
| SYS-EVAL-001-NET | 5.1, 21.1-21.2 | runtime network confinement nodes | 在应用容器出口抓取连接目的地，只允许 work order 规定的 PostgreSQL、mail、identity；不能凭 Compose 文件推断实际网络行为。 | blocked_by_fixture |
| SYS-EVAL-001-REDACTION | 2.4-2.13, 5.2-5.4, 15.4-15.6 | health/log/metric/audit secrecy nodes | 固定请求窗口，收集 HTTP 响应、容器 stdout/stderr、metrics 和 audit 记录；用 work order 第 5.4 节 secret 集合及客户 fixture 做扫描。 | partial |
| SYS-EVAL-001-AUTHZ | 7.1-7.13, 8.1-8.10 | role/scope/authorization nodes | 使用 `annexes/city-directory.json` 的部门、district、staff 和 constituent，构造同部门、跨部门、同 district、跨 district、撤权后旧 session 的成对请求。 | partial |
| SYS-EVAL-001-PUBLISH | 13.1-13.40 | branding/content/help lifecycle nodes | 先读取未发布状态，再以 platform administrator 执行 draft -> publish -> version -> rollback；每一步保存版本、发布状态和公开读取结果。初始未发布的 404 不能代替发布后的读取测试。 | partial |
| SYS-EVAL-001-EXPORT | 18.1-18.15 | audit/contact export nodes | 按 `annexes/export-schemas.md` 做 UTF-8、header、字段、顺序、分页和敏感字段的结构化比较；同时检查导出审计事件。 | partial |

## 使用规则

1. 新 case 只能引用 work order 已有的 locator；本索引不能创造新的业务状态码、字段或权限。
2. `planned` case 先加入 case registry；没有可观测夹具时保留 `partial` 或 `blocked_by_fixture`，不得伪装为通过。
3. 如果实现选择导致多个合法结果，case 必须声明 Alternative 或 Invariant，而不是复制参考实现的具体字符串。
4. 每次运行报告分别保存 `claim`（覆盖声明）和 `execution`（本次结果）。

## 精确节点索引

以下定位点统一来源于 `specification-first/episodes/C311-REF-SYS/R/work-order.md`；节点在当前Contract DAG唯一存在。

| 补充索引 | work order locator | 精确DAG节点 |
| --- | --- | --- |
| SYS-EVAL-001-REDACTION | 2.1 | `SYS-WO-2-1` |
| SYS-EVAL-001-REDACTION | 2.2 | `SYS-WO-2-2` |
| SYS-EVAL-001-REDACTION | 2.3 | `SYS-WO-2-3` |
| SYS-EVAL-001-REDACTION | 2.4 | `SYS-WO-2-4` |
| SYS-EVAL-001-REDACTION | 2.5 | `SYS-WO-2-5` |
| SYS-EVAL-001-REDACTION | 2.6 | `SYS-WO-2-6` |
| SYS-EVAL-001-REDACTION | 2.7 | `SYS-WO-2-7` |
| SYS-EVAL-001-REDACTION | 2.8 | `SYS-WO-2-8` |
| SYS-EVAL-001-REDACTION | 2.9 | `SYS-WO-2-9` |
| SYS-EVAL-001-REDACTION | 2.9(a) | `SYS-WO-2-9-A` |
| SYS-EVAL-001-REDACTION | 2.9(b) | `SYS-WO-2-9-B` |
| SYS-EVAL-001-REDACTION | 2.10 | `SYS-WO-2-10` |
| SYS-EVAL-001-REDACTION | 2.11 | `SYS-WO-2-11` |
| SYS-EVAL-001-REDACTION | 2.12 | `SYS-WO-2-12` |
| SYS-EVAL-001-REDACTION | 2.13 | `SYS-WO-2-13` |
| SYS-EVAL-001-FAULT | 4.5 | `SYS-WO-4-5` |
| SYS-EVAL-001-FAULT | 4.6 | `SYS-WO-4-6` |
| SYS-EVAL-001-NET | 5.1 | `SYS-WO-5-1` |
| SYS-EVAL-001-NET | 5.1(a) | `SYS-WO-5-1-A` |
| SYS-EVAL-001-NET | 5.1(b) | `SYS-WO-5-1-B` |
| SYS-EVAL-001-NET | 5.1(c) | `SYS-WO-5-1-C` |
| SYS-EVAL-001-REDACTION | 5.2 | `SYS-WO-5-2` |
| SYS-EVAL-001-REDACTION | 5.3 | `SYS-WO-5-3` |
| SYS-EVAL-001-REDACTION | 5.4 | `SYS-WO-5-4` |
| SYS-EVAL-001-AUTHZ | 7.1 | `SYS-WO-7-1` |
| SYS-EVAL-001-AUTHZ | 7.1[public_visitor] | `SYS-WO-7-1-PUBLIC_VISITOR` |
| SYS-EVAL-001-AUTHZ | 7.1[constituent] | `SYS-WO-7-1-CONSTITUENT` |
| SYS-EVAL-001-AUTHZ | 7.1[service_agent] | `SYS-WO-7-1-SERVICE_AGENT` |
| SYS-EVAL-001-AUTHZ | 7.1[supervisor] | `SYS-WO-7-1-SUPERVISOR` |
| SYS-EVAL-001-AUTHZ | 7.1[department_manager] | `SYS-WO-7-1-DEPARTMENT_MANAGER` |
| SYS-EVAL-001-AUTHZ | 7.1[platform_administrator] | `SYS-WO-7-1-PLATFORM_ADMINISTRATOR` |
| SYS-EVAL-001-AUTHZ | 7.1[workflow_designer] | `SYS-WO-7-1-WORKFLOW_DESIGNER` |
| SYS-EVAL-001-AUTHZ | 7.2 | `SYS-WO-7-2` |
| SYS-EVAL-001-AUTHZ | 7.3 | `SYS-WO-7-3` |
| SYS-EVAL-001-AUTHZ | 7.4 | `SYS-WO-7-4` |
| SYS-EVAL-001-AUTHZ | 7.5 | `SYS-WO-7-5` |
| SYS-EVAL-001-AUTHZ | 7.6 | `SYS-WO-7-6` |
| SYS-EVAL-001-AUTHZ | 7.7 | `SYS-WO-7-7` |
| SYS-EVAL-001-AUTHZ | 7.8 | `SYS-WO-7-8` |
| SYS-EVAL-001-AUTHZ | 7.9 | `SYS-WO-7-9` |
| SYS-EVAL-001-AUTHZ | 7.10 | `SYS-WO-7-10` |
| SYS-EVAL-001-AUTHZ | 7.11 | `SYS-WO-7-11` |
| SYS-EVAL-001-AUTHZ | 7.12 | `SYS-WO-7-12` |
| SYS-EVAL-001-AUTHZ | 7.13 | `SYS-WO-7-13` |
| SYS-EVAL-001-AUTHZ | 8.1 | `SYS-WO-8-1` |
| SYS-EVAL-001-AUTHZ | 8.2 | `SYS-WO-8-2` |
| SYS-EVAL-001-AUTHZ | 8.3 | `SYS-WO-8-3` |
| SYS-EVAL-001-AUTHZ | 8.4 | `SYS-WO-8-4` |
| SYS-EVAL-001-AUTHZ | 8.5 | `SYS-WO-8-5` |
| SYS-EVAL-001-AUTHZ | 8.6 | `SYS-WO-8-6` |
| SYS-EVAL-001-AUTHZ | 8.7 | `SYS-WO-8-7` |
| SYS-EVAL-001-AUTHZ | 8.8 | `SYS-WO-8-8` |
| SYS-EVAL-001-AUTHZ | 8.9 | `SYS-WO-8-9` |
| SYS-EVAL-001-AUTHZ | 8.10 | `SYS-WO-8-10` |
| SYS-EVAL-001-TIME | 9.9 | `SYS-WO-9-9` |
| SYS-EVAL-001-TIME | 9.10 | `SYS-WO-9-10` |
| SYS-EVAL-001-TIME | 10.15 | `SYS-WO-10-15` |
| SYS-EVAL-001-TIME | 10.19 | `SYS-WO-10-19` |
| SYS-EVAL-001-FAULT | 11.22 | `SYS-WO-11-22` |
| SYS-EVAL-001-FAULT | 11.23 | `SYS-WO-11-23` |
| SYS-EVAL-001-FAULT | 11.24 | `SYS-WO-11-24` |
| SYS-EVAL-001-TIME | 11.27 | `SYS-WO-11-27` |
| SYS-EVAL-001-PUBLISH | 13.1 | `SYS-WO-13-1` |
| SYS-EVAL-001-PUBLISH | 13.2 | `SYS-WO-13-2` |
| SYS-EVAL-001-PUBLISH | 13.3 | `SYS-WO-13-3` |
| SYS-EVAL-001-PUBLISH | 13.4 | `SYS-WO-13-4` |
| SYS-EVAL-001-PUBLISH | 13.5 | `SYS-WO-13-5` |
| SYS-EVAL-001-PUBLISH | 13.6 | `SYS-WO-13-6` |
| SYS-EVAL-001-PUBLISH | 13.6[Branding] | `SYS-WO-13-6-BRANDING` |
| SYS-EVAL-001-PUBLISH | 13.6[Content] | `SYS-WO-13-6-CONTENT` |
| SYS-EVAL-001-PUBLISH | 13.6[Help] | `SYS-WO-13-6-HELP` |
| SYS-EVAL-001-PUBLISH | 13.7 | `SYS-WO-13-7` |
| SYS-EVAL-001-PUBLISH | 13.8 | `SYS-WO-13-8` |
| SYS-EVAL-001-PUBLISH | 13.9 | `SYS-WO-13-9` |
| SYS-EVAL-001-PUBLISH | 13.10 | `SYS-WO-13-10` |
| SYS-EVAL-001-PUBLISH | 13.11 | `SYS-WO-13-11` |
| SYS-EVAL-001-PUBLISH | 13.12 | `SYS-WO-13-12` |
| SYS-EVAL-001-PUBLISH | 13.13 | `SYS-WO-13-13` |
| SYS-EVAL-001-PUBLISH | 13.14 | `SYS-WO-13-14` |
| SYS-EVAL-001-PUBLISH | 13.15 | `SYS-WO-13-15` |
| SYS-EVAL-001-PUBLISH | 13.16 | `SYS-WO-13-16` |
| SYS-EVAL-001-PUBLISH | 13.17 | `SYS-WO-13-17` |
| SYS-EVAL-001-PUBLISH | 13.18 | `SYS-WO-13-18` |
| SYS-EVAL-001-PUBLISH | 13.19 | `SYS-WO-13-19` |
| SYS-EVAL-001-PUBLISH | 13.20 | `SYS-WO-13-20` |
| SYS-EVAL-001-PUBLISH | 13.21 | `SYS-WO-13-21` |
| SYS-EVAL-001-PUBLISH | 13.22 | `SYS-WO-13-22` |
| SYS-EVAL-001-PUBLISH | 13.23 | `SYS-WO-13-23` |
| SYS-EVAL-001-PUBLISH | 13.24 | `SYS-WO-13-24` |
| SYS-EVAL-001-PUBLISH | 13.25 | `SYS-WO-13-25` |
| SYS-EVAL-001-PUBLISH | 13.26 | `SYS-WO-13-26` |
| SYS-EVAL-001-PUBLISH | 13.27 | `SYS-WO-13-27` |
| SYS-EVAL-001-PUBLISH | 13.28 | `SYS-WO-13-28` |
| SYS-EVAL-001-PUBLISH | 13.28(a) | `SYS-WO-13-28-A` |
| SYS-EVAL-001-PUBLISH | 13.28(b) | `SYS-WO-13-28-B` |
| SYS-EVAL-001-PUBLISH | 13.28(c) | `SYS-WO-13-28-C` |
| SYS-EVAL-001-PUBLISH | 13.29 | `SYS-WO-13-29` |
| SYS-EVAL-001-PUBLISH | 13.30 | `SYS-WO-13-30` |
| SYS-EVAL-001-PUBLISH | 13.31 | `SYS-WO-13-31` |
| SYS-EVAL-001-PUBLISH | 13.32 | `SYS-WO-13-32` |
| SYS-EVAL-001-PUBLISH | 13.33 | `SYS-WO-13-33` |
| SYS-EVAL-001-PUBLISH | 13.34 | `SYS-WO-13-34` |
| SYS-EVAL-001-PUBLISH | 13.35 | `SYS-WO-13-35` |
| SYS-EVAL-001-PUBLISH | 13.35(a) | `SYS-WO-13-35-A` |
| SYS-EVAL-001-PUBLISH | 13.35(b) | `SYS-WO-13-35-B` |
| SYS-EVAL-001-PUBLISH | 13.36 | `SYS-WO-13-36` |
| SYS-EVAL-001-PUBLISH | 13.37 | `SYS-WO-13-37` |
| SYS-EVAL-001-PUBLISH | 13.38 | `SYS-WO-13-38` |
| SYS-EVAL-001-PUBLISH | 13.39 | `SYS-WO-13-39` |
| SYS-EVAL-001-PUBLISH | 13.40 | `SYS-WO-13-40` |
| SYS-EVAL-001-REDACTION | 15.4 | `SYS-WO-15-4` |
| SYS-EVAL-001-REDACTION | 15.5 | `SYS-WO-15-5` |
| SYS-EVAL-001-REDACTION | 15.6 | `SYS-WO-15-6` |
| SYS-EVAL-001-FAULT | 16.23 | `SYS-WO-16-23` |
| SYS-EVAL-001-FAULT | 16.24 | `SYS-WO-16-24` |
| SYS-EVAL-001-FAULT | 16.25 | `SYS-WO-16-25` |
| SYS-EVAL-001-FAULT | 16.26 | `SYS-WO-16-26` |
| SYS-EVAL-001-FAULT | 16.27 | `SYS-WO-16-27` |
| SYS-EVAL-001-FAULT | 16.30 | `SYS-WO-16-30` |
| SYS-EVAL-001-FAULT | 16.31 | `SYS-WO-16-31` |
| SYS-EVAL-001-FAULT | 16.31(a) | `SYS-WO-16-31-A` |
| SYS-EVAL-001-FAULT | 16.31(b) | `SYS-WO-16-31-B` |
| SYS-EVAL-001-FAULT | 16.32 | `SYS-WO-16-32` |
| SYS-EVAL-001-TIME | 17.9 | `SYS-WO-17-9` |
| SYS-EVAL-001-EXPORT | 18.1 | `SYS-WO-18-1` |
| SYS-EVAL-001-EXPORT | 18.2 | `SYS-WO-18-2` |
| SYS-EVAL-001-EXPORT | 18.3 | `SYS-WO-18-3` |
| SYS-EVAL-001-EXPORT | 18.4 | `SYS-WO-18-4` |
| SYS-EVAL-001-EXPORT | 18.5 | `SYS-WO-18-5` |
| SYS-EVAL-001-EXPORT | 18.6 | `SYS-WO-18-6` |
| SYS-EVAL-001-EXPORT | 18.7 | `SYS-WO-18-7` |
| SYS-EVAL-001-EXPORT | 18.8 | `SYS-WO-18-8` |
| SYS-EVAL-001-EXPORT | 18.9 | `SYS-WO-18-9` |
| SYS-EVAL-001-EXPORT | 18.10 | `SYS-WO-18-10` |
| SYS-EVAL-001-EXPORT | 18.11 | `SYS-WO-18-11` |
| SYS-EVAL-001-EXPORT | 18.12 | `SYS-WO-18-12` |
| SYS-EVAL-001-EXPORT | 18.13 | `SYS-WO-18-13` |
| SYS-EVAL-001-EXPORT | 18.14 | `SYS-WO-18-14` |
| SYS-EVAL-001-EXPORT | 18.15 | `SYS-WO-18-15` |
| SYS-EVAL-001-NET | 21.1 | `SYS-WO-21-1` |
| SYS-EVAL-001-NET | 21.2 | `SYS-WO-21-2` |
| SYS-EVAL-001-FAULT | 21.5 | `SYS-WO-21-5` |
| SYS-EVAL-001-FAULT | 21.6 | `SYS-WO-21-6` |
| SYS-EVAL-001-FAULT | 21.7 | `SYS-WO-21-7` |
