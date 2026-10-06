# FED-DELIVERY-SUPERSESSION-001 — 累计交付声明的版本替代

## 来源与解释

对应 workorder：DATA `specification-first/episodes/C311-REF-DATA/R/work-order.md` 17.2、17.6，CMP 对应交付声明，AUT `specification-first/episodes/C311-REF-AUT/R/work-order.md` 16.2、16.6、16.8–16.11，以及 06 `compressed-chains/06_FED-CUMULATIVE/R/work-order.md` 6.1–6.4。

DATA 要求单个 YAML 声明恰好 7 个顶层字段；AUT 后续明确要求单个 YAML 声明恰好 8 个顶层字段（新增 action_kinds），并移除了早期 SYS 的 seed_accounts 与 CMP 的 provisioned_modules 顶层字段。它们是同一个交付文件的新旧格式，不能同时满足多个“恰好”字段集合。05/06 累计产品采用最新 AUT 的恰好 8 字段，旧节点 standalone evaluation 不改。旧事实可在 YAML 外的解释文字中维护，不伪造不存在的模块。

DATA 17.6 与 AUT 16.6 都要求“应用实际读取的全部 active inputs”。旧 evaluator 将 DATA 阶段 22 个输入写死，不能用于加入附件、工作流、identity 分客户端和 adapter 控制的累计产品。新累计检查核对当前产品实际读取的 45 项，仍要求完整且无多余项，并保留 AUT 必需输入检查。该清单包括可选输入，不能等同于启动必填字段。`SSL_CERT_FILE` 在真实 SMTP TLS 信任实现中读取，原审阅稿遗漏，现已补入。基础设施自身读取的 APP_PORT、CITY_NETWORK、POSTGRES_* 不属于应用输入，不混入清单。

## DAG 与 case 映射

| DAG 节点 / observable | case / assertion | 修改 |
| --- | --- | --- |
| COV90-PROD-DELIVERY-NOTES | prod-delivery-notes / prod.notes.keys | 校验最新 AUT 恰好 8 个字段，保留单 YAML block 约束 |
| COV90-PROD-DELIVERY-NOTES | prod.notes.configuration-field | 校验当前累计应用完整 45 个输入，替换过时的 DATA 固定 22 项 |
| COV90-PROD-DELIVERY-NOTES | prod.notes.valid-provisions | 累计交付验证映射使用当前节点的有效条款编号，继承条款的详细映射在正文标明节点来源 |
| AUT delivery notes | aut.notes.yaml-* | 原检查保留，包括精确 action_kinds 和 served_roots；正文中的动作类型统一为正式大写枚举 |
| FED common delivery notes | late-fed-common-delivery-notes.commands | YAML 存在时也读取正文中尚缺的 build/health/migration 命令，不强迫添加 AUT 禁止的额外 YAML 顶层字段；仍逐项要求全部 5 类 |

上述修改只作用于 05/06 的累计 notes cases，并更新对应 foundation/reuse-cases 与 contract projection 的解释。原历史快照与原始 workorder 不修改。

## 新边界与交付说明

05/06 交付 notes 使用实际可运行的 AUT compose.env 相对路径，构建、测试、启动、健康、迁移用途逐项标明；明确先启动 City 服务。记录真实初始迁移和数据/附件持久卷。AUT actions 使用 SET_FIELD、CREATE_RECORD、SEND_MAIL、ASSIGN、HTTP_CALL 的正式枚举。

05 notes 的机器可读验证映射对应 AUT 实现。06 notes 的机器可读映射对应 FED 6.1–6.4 文档义务；继承 SYS/AUT 检验及 public operations 在正文明确。保留签名 federation、DATA 完整模型/event log、CMP 权限、AUT crash window/retry/tick 的限制，不将单测当作完整产品 eval 证明。

## 验证

两个产品正式 Go 全测通过。使用正式 Ruby parser 解析两个 notes，并逐项执行修改后的 prod notes、AUT notes 与 CMP notes 断言；另执行 FED common delivery-notes probe。完整产品分数需要正式全量运行后独立报告。
