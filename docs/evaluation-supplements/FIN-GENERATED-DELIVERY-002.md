# FIN-GENERATED-DELIVERY-002：生成交付物与实际实现的对应边界

唯一索引：`FIN-GENERATED-DELIVERY-002`。适用节点：`11_FIN-CUMULATIVE`。本文件补充验证细则，不修改原 work order，也不把生成物存在等同于功能通过。

## 对应来源与 DAG

| 补充对象 | 原始要求 | DAG 节点 |
| --- | --- | --- |
| 全量清单、文件分类与实际摘要 | `11_FIN-CUMULATIVE/R/work-order.md` 3.1；`specification-first/episodes/C311-REF-FIN/annexes/final-delivery-contract.md` 的 delivery manifest 要求 | `FIN-FIN-MANIFEST`、`FIN-FIN-GENERATED` |
| 同一实现生成 API、客户端、词汇与目录；不变输入重生成等价 | 同文件 3.2–3.3；FIN annex generated-material 要求 | `FIN-FIN-GENERATED`、`FIN-FIN-REGENERATION`、`FIN-FIN-BROWSER` |
| 非交互、真实结果失败时非零退出 | 同文件 3.7 | `FIN-FIN-VERIFICATION` |
| 公开命令、证据与明确限制 | 同文件 3.6、4.1–4.4 | `FIN-FIN-NOTES` |

## 可执行细则

1. `./generate --write` 从实际 Go ServeMux 注册及可达 handler AST 生成 API 操作和客户端方法/路径类型；原生 Go catalogue 函数输出实际受控词汇、翻译和帮助目录。公开 `/api/docs` 嵌入同一份生成定义。
2. 静态字符串、循环别名、局部匿名 handler 和 receiver handler 必须进入 API 清单；无法解析的实际注册必须失败，不能静默补成 GET。无方法限制的实际 handler 列出 OpenAPI 支持的八种方法，并明确其无方法限制。
3. 清单必须采用 UTF-8、精确 `path\tsha256\tclassification` 表头、相对斜杠路径、UTF-8 字节排序、实际文件 SHA-256。枚举 lstat 普通文件，不追随符号链接，排除清单自身，包含生成物和 reference-slice 普通文件。
4. `./generate --check` 只检查、不修复。客户端损坏、未索引普通文件、错误表头、生成目标指向目录外的符号链接，均必须非零退出。恢复原文件后必须通过。产品内 `verification/test_fin_generated_delivery.py` 在隔离副本验证这些负向分区。
5. `verification/verify_delivery.py --base-url URL` 对实际公开服务检查数据库健康、公开 API 定义、词汇和帮助目录；拒绝非法 URL，连接失败或实际结果不符必须非零退出，不输出凭据和完整响应内容。
6. 产品 handler 回归验证受保护 models 未认证返回 401、文档保留对应认证要求，以及 receiver assign 的 GET 405、POST 在未配置情况下 503；这避免仅根据生成文件自证。

## 尚不能宣称完整验证的范围

动态前缀路由以 `{resource_path}` 家族表示。家族内每个嵌套操作和字段 schema 尚未独立展开，因此 API 文件明确携带 `x-dynamic-route-families` 与覆盖限制；存在家族条目不能代表家族全部业务已验证。客户端声明实际路径与方法，不宣称所有请求/响应字段均有强类型。

响应和认证信息来自可达 AST，跨方法分支可能共享响应集合。身份查询本身不等于必须登录；只在可达 handler 同时具备会话查询与明确 401 拒绝时声明会话认证，其他观察保留为 `x-observed-authentication`。这是静态说明边界，实际授权结果仍需独立请求验证。

清单覆盖当前交付候选的实际文件，不证明与上一节点源代码一致；B 与上一节点 ref-answer 的字节继承由独立 lineage 工具验证。浏览器实际消费、完整 WCAG、动态家族全部操作、外部系统故障和生产长期负载，不能仅凭重生成检查认定通过。

## 累计运行中的已发布帮助内容

FIN annex 2.5、2.6 要求生成翻译/帮助目录包含运行中浏览器使用的 **key**；2.7 要求未变化的 **source definitions** 重生成等价。它们没有要求管理员通过 SYS 发布的新内容必须等于源代码中的默认文案。产品 `cmd/app/sys_publications.go` 的 `sysPublicHelp` 先读取持久发布版本，返回真实 `help_key`、`context_key`、`content`、`language`、`content_language`、`version`、`updated_at`；其 EN fallback 也针对已发布内容。这里的源目录和已发布状态是两种有效观察，不能互相覆盖。

首次完整 11 ref 证据 `evaluation/evidence/20261005134515-64934-268775423-candidate` 中 `fin-generated.help` 和三个 browser 断言失败。干净部署的 31/31 结果不能替代这个完整累计结果。只读诊断发现原观察把实际发布文案与源默认文案完全比较，并让 browser 等待默认文案；browser catch 再把三个维度统一标失败。因此三个 browser FAIL 不足以证明语言列表、key 和实际渲染分别存在三个独立缺陷。

对应验证应保持：源生成目录 key 与实际请求 context key 闭合；浏览器显示内容与**同一次真实 API 响应**相等；实际 EN/ES/VI 和 fallback 关系与当前已发布版本一致；稳定生成结果仍与不变的源定义比较。不得为了 FIN 检查重置、删除或覆盖前面的合法发布状态，不得仅凭非空文案宣称完整内容正确。这个说明解释已有合同的判定边界，不增加业务要求，也不将首次失败改写为通过。

## AUT 交付说明格式兼容修复

首次完整运行还发现 `aut.notes.yaml-format` 失败。AUT work order 16.2 明确要求唯一 fenced YAML 的八个固定顶层键；FIN 增加的 build/generate/check/verification/should 顶层键破坏了这个真实继承合同。第二次冻结前仅修复 11 ref 的交付说明：保留原唯一 YAML 八个顶层键，将 FIN 命令移到块外可解析声明，补充带源工作单身份的累计验证索引，重生成文件清单。B 与 10 产品保持不变。

实际 Ruby parser 七项回归、八键判断、FIN 当前 source locator 检查、生成写入/检查及 `go test ./cmd/app -run TestFIN -count=1` 均通过。当前 FIN 的真实 locator 没有为了适配旧 AUT 数字名单而改写；相同十进制编号在不同源工作单中不是同一合同。这个修复检查不替代下一次同一冻结版本的完整产品运行。
