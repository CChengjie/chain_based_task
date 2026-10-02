# SYS Contract DAG 评测

本目录按 `R/contract-dag.yaml` 生成，使用 C311 v6 配置和自包含运行器。DAG 是此次评测的规范输入，`manifest.behavior` 绑定 `R/work-order.md`，并继承 `01_FND-CUMULATIVE` 的前序节点。未改动 DAG、work-order、B、ref-answer 或 task.yaml。

## 使用

需要 Bash、Docker Compose v2、curl、jq、Ruby（标准库 JSON/Psych）及运行器列出的系统工具。Docker 镜像首次构建需要可用的镜像源。

在本目录运行：

```bash
bash ./run.sh --validate-only
bash ./run.sh ../ref-answer/customer-system
bash ./run.sh /absolute/path/to/candidate/customer-system
bash ./run.sh --release
```

`--validate-only` 不启动 Docker、不创建 evidence。单独传入 ref 路径时，公开入口仍把运行角色记为 candidate；`--release` 按 ref/B 角色分别运行固定目录，并生成汇总报告。每次运行保留独立 evidence，不复用历史 PASS。运行中业务失败返回 10，严格对照未通过返回 40；环境或配置错误分别返回 20/30。

## 覆盖与评分

| 项目 | 数量 |
| --- | ---: |
| DAG Contract / observable | 242 / 577 |
| DAG 边 / reference gap | 6 / 0 |
| 案例 / 业务断言 / 生命周期控制 | 88 / 770 / 3 |
| active / partial / deferred | 50 / 40 / 152 |
| 有执行断言 / 未执行的 observable | 209 / 368 |
| active 权重 / 全部 Contract 权重 | 103 / 589 |

active 才进入分数。partial 的实际断言照常执行，失败保留，并影响严格 ref validation；deferred 没有执行断言。`contract-evaluators.json` 对每个节点逐项保存缺少的夹具、测量和 `unverified_observable_ids`。50/50 executed 表示 active 集合全部执行，不能解释为全部 242 个 Contract 均被充分验证。

DAG 中 0 reference gap 也不表示所有上游需求已解析。其 source obligation inventory 仍有 13 项 `unresolved_reference`：`1.2`、`13.1#split-1`、`13.29#split-1`、`13.31#split-1`、`18.12`、`18.13`、`18.14`、`19.1`、`19.3`、`19.6`、`19.7`、`21.5`、`21.8`。本包保留 DAG 原始库存，不将这些条目伪装成已执行合同。报告的 242/242 requirement coverage 仅表示 DAG 支持节点的库存映射。

## 运行边界

- 接口、状态码、错误值均按 DAG；不使用参考实现的旧 `/api/v1/auth/login` 或 `/api/v1/system/attachments` 代替规范接口。
- 不以 `X-Actor` 冒充认证，不猜测目录账户、管理员口令或有效会话。
- 缺少根目录 `docker-compose.yml` 时，运行器提供临时 application + PostgreSQL，使公共接口仍能实际运行。该临时配置不能满足候选部署文件断言，相关断言明确失败。
- SMTP/IdP 的 baseline 地址固定为独立评测容器 `c311-eval-unavailable:9`。运行前验证目标端口没有监听，并通过运行配置覆盖实际 application 的三个连接输入。该容器只建立拒连条件，不实现邮件或身份服务。静态 Compose 检查始终读取候选原始配置，不读取评测覆盖后的部署配置。
- 仅 HTTP 可达作为生命周期准备条件；健康状态码由业务断言评判。四个非法启动变体检查 SESSION_SECRET、HTTP_METRICS、MAIL_SENDER、OIDC_ISSUER_URL；只在真实观察到 HTTP 监听时判拒绝配置失败。未监听又未在测量窗口内退出的情况记录为环境/测量超时，不伪称业务负例。
- `request.session` 使用隔离的真实 curl Cookie jar；`response_header` 的 `all:true` 保留全部同名响应头。交付说明解析支持真正的 Markdown fenced YAML，拒绝多文档、重复键、危险对象和别名。
- 数据库恢复、账号验证及授权矩阵、邮件 STARTTLS/投递/重试、OIDC/SAML 完整流程、附件输入协议、真实 SQL 持久化、并发和时间推进等尚缺所需夹具或测量。本次没有真实浏览器 E2E、完整候选替代实现或业务语义 mutant 校准。

B 中已有的固定健康响应由其 `cmd/app/01_fnd01.go` 实现，因此 FUTURE-CONFIGURATION-INDEPENDENCE 和 OPTIONAL-DEPENDENCY-HEALTH-INDEPENDENCE 的 B 期望为 `PASS_ALREADY_PRESENT`；最终 B 运行进一步验证这一点。其余 active delta 期望保持 NON_PASS。严格发布仍要求 ref 全部 active 和已执行 partial 检查通过，未放宽发布门槛。

## 格式与运行器校准

技能 finalize、只读 validate 和 `run.sh --validate-only` 均已执行。源 DAG SHA-256：`83494a9157caef38b90e76bf84e73e187c367873b442309768e217b128785958`。

本地抽取真实 runner 函数，用真实 curl HTTP 验证 Cookie 会话及多响应头，并检查 YAML parser 与 request schema，34/34 通过。通信谓词离线正反样例 109/109 通过；身份 12 种谓词正反输入通过；交付说明 9 种谓词及引用格式边界通过。这些只证明相应评测操作/谓词，不代表产品流程通过。完整运行结果如下，早期开发中生成的 evidence 保留但不用于最终结论。

## 本次实际运行结果

| 运行 | 状态 | active 分数 | Contract 通过 / 失败 | 原子断言通过 / 失败 |
| --- | --- | ---: | ---: | ---: |
| release 的 B | CANDIDATE_FAIL（10） | 67.43 | 40 / 10 | 505 / 268 |
| release 的 ref | CANDIDATE_FAIL（10） | 21.23 | 8 / 42 | 113 / 660 |

原子断言包含 770 条业务断言与 3 条生命周期控制。B/ref 均构建、启动并通过 HTTP 可达控制，清理成功。这里的分数只使用 active 权重 103，不代表其余 486 权重已经通过。

严格 `--release` 返回 **40**，原因是 ref Positive Validation 失败。没有把 ref 的404当作接口允许结果，也没有把实现失败改成deferred来提高分数。每次 release 的完整报告和逐合同对照写入各自的 evidence 目录。

主要失败包括规范账户注册/校验、语言设置/Cookie/非法值处理，以及缺少根目录 DELIVERY-NOTES.md；部分覆盖断言还暴露缺少原始 Compose、非法启动参数仍开启HTTP监听、缺少规定配置诊断等问题。大量规范路径在当前 ref 返回404。其余未验证的认证、状态变化、邮件、身份、附件和持久化要求不能据此宣称通过。

此前 `20260922031714-*` 是初始评测运行，`20260922032034-*` 是运行器校准阶段结果，后者曾把新增评测运行配置文件里的生成凭据误算作候选泄露。该扫描已只排除这个评测输入文件，实际响应、日志和证据仍扫描；以上最终运行重新执行并验证命中数为0。旧证据保留以便追溯，不作为最终候选结论。

另用真实 Docker 和当前 runner 的原始函数完成两项启动分类校准：延迟4秒且不监听的合法非零退出通过，错误开启HTTP的变体被真实监听探测判失败；两项均验证显式环境变量覆盖。校准结果保存在 `authoring-validation.json`，不增加业务覆盖声明。
