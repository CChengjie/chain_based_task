# FND-SYS-EVAL-002：累积评测中的继承测试与边界观察

唯一索引：`FND-SYS-EVAL-002`。适用于 DATA、CMP、AUT 累积节点中的 `01_FND-CUMULATIVE` 与 `02_SYS-CUMULATIVE` 来源。补充的是测试观察步骤和输入划分，不新增客户业务要求，不把 observation 预算解释为新的业务 SLA。

来源文件是 `specification-first/episodes/C311-REF-FND/R/work-order.md` 和 `specification-first/episodes/C311-REF-SYS/R/work-order.md`。实际逐项 DAG 节点、case、断言及源定位在 `docs/FND-SYS-CASE90-inventory.md` 与 `tools/coverage90/foundation/source-ledger.json` 中，源文件和独立 Python 测试函数快照在 `foundation/R`、`foundation/source-snapshots`、`foundation/sys-body` 中。`bundle-bindings.json` 固定全部打包文件指纹。

## 观察矩阵

| 编号 | 补充来源定位 | 对应 case / DAG | 补充观察方式和期望 | 性质 |
|---|---|---|---|---|
| FND-SYS-EVAL-002-B01 | FND 4.1 各输入行、4.2–4.5；SYS 4.1 各输入行、4.2–4.4 | inherited 配置 case / `FND-STARTUP-CONFIGURATION`、对应 SYS 配置节点 | 单次只改变一项输入；缺失、空值、语法错误分别观察非零退出、listener 未开启、JSON 指明该 input、原值与秘密不泄漏。仍需补全尚无驱动的所有等价类。 | 输入划分 |
| FND-SYS-EVAL-002-B02 | SYS 6.3–6.9、9.3–9.4、10.1–10.3 | `cov90-sys-registration-lowercase-duplicate`、原 SYS identity Python cases；对应账户/密码节点 | email 与 login 碰撞分开；大小写分开；新地址与已存在地址公开结果相同；长度边界 11/12/128/129、字符类别排列、缺失与畸形字段。 | 原规格边界 |
| FND-SYS-EVAL-002-B03 | SYS 6.11–6.13、10.5–10.9、10.22–10.27、9.11–9.14 | profile/password/identifier/signout 原生关系 case 与 Python cases | 同一账户使用独立 cookie jar。修改后验证调用会话保留、另一会话吊销、旧密码不可用、遗漏字段保留；注销只影响该会话。测试专用账户避免破坏交付账户。 | 关系观察 |
| FND-SYS-EVAL-002-B04 | SYS 7.1 各角色行、8.1–8.5、12.13、13.32、18.11 | `cov90-sys-admin-denied-*` 与 SYS role matrix Python cases | 使用真实登录会话，不靠构造角色 header；逐角色实际请求 protected endpoint，检查 401/403 以及拒绝后的状态不变。 | 权限边界 |
| FND-SYS-EVAL-002-B05 | SYS 13.6 各 family、13.7–13.21、13.33–13.40 | `cov90-sys-publication-branding/content/help`；对应 draft/publication/history 节点 | draft、preview、publish、再次 publish、history、rollback 是完整请求链；If-Match 缺失、陈旧、正确版本分别请求；失败后再次读记录。 | 原规格关系观察 |
| FND-SYS-EVAL-002-B06 | SYS 14.4–14.8；FND 12.18；SYS 13.28 | authenticated-language/catalogue-fallback 与 SYS full language Python case | 查询、cookie、账户偏好、默认 EN 分开；report_creation 的 VI 缺词时验证英语正文及 EN content_language；无效语言不能改 cookie 或账户。 | 输入优先级与既有 annex 边界 |
| FND-SYS-EVAL-002-B07 | SYS 15.1–15.16、18.1–18.14 | audit-shape/filters/immutability/export 与 SYS service/export Python cases | 要求非空事件再判断字段，避免空集合上 all 自动为真；event ID 与请求关联 ID 保留关系；CSV 以真实输出观察；before/after 不能要求输出密码、hash、token。 | 观察程序 |
| FND-SYS-EVAL-002-B08 | SYS 16.4、16.6–16.9、16.17–16.33 | mail-preview/mail-idempotency/new-key 与 SYS SMTP/outage Python cases | 清空 subject、recipient、text_body 分开；禁止标签/属性移除但文本保留；重放身份稳定，内容/actor 改变冲突；新 key 仍尝试；真实 SMTP 收件数、STARTTLS、retry 时序必须经 City 夹具观察。 | 输入与副作用边界 |
| FND-SYS-EVAL-002-B09 | SYS 17.1–17.20 | attachment-* 原生 case 与 SYS attachment Python cases | 5 种合法媒体分别请求；basename 1/120/121；10 MiB/10 MiB+1 在真实 Python case 内构造；二进制下载精确 base64 比较；匿名、所有者、他人、管理员及 token 替 ID 分开。 | 原规格边界与关系 |
| FND-SYS-EVAL-002-B10 | SYS 19.9–19.13、FND 10.1/11.7 | recreation-persistence 与 SYS changed-state/restart Python cases | 保存真实 ID、时间和值，保留 PostgreSQL volume 重启和 recreation，再比较；不能先忽略这些字段后声称持久性成立。 | 关系观察 |

## 夹具、执行与契约冲突

`python_case` 只接收白名单 `SYS-*` case ID，执行打包的真实测试函数，不接收 candidate 指定的 command 或 module。运行环境缺 City mail/identity fixture 时明确输出 `blocked`；产品断言不满足输出 `fail`；只有实际函数完成才输出 `pass`。禁止把旧 SYS 保存的 PASS 转移成当前候选结果。HTTP 请求观察只保存方法、路径、状态和响应摘要，不保存 raw 密码或 token。

原 SYS delivery-notes 的精确键集合和未来 active-input 判断已经受到 DATA/CMP/AUT 后续规则覆盖，因此不移植 `SYS-OPS-DELIVERY-NOTES` 与 `SYS-OPS-FUTURE-CONFIG` 的旧精确断言。保留通用文件存在、声明字段和 YAML block 个数的部分观察；继承中被替代的精确规则不能假装仍要求原集合。

部分 API 仅规定成功后的行为，没有固定成功状态码；新增观察不得以个人习惯新增唯一状态码。密码错误必须拒绝和不改变状态，错误状态的具体允许范围由既有 typed-error 规则约束，不能把实现偶然返回的 422 当作 workorder 新要求。对现有旧测试函数仍可能存在的严格实现假设，应保留 partial 并报告失败原因，不能通过删断言或猜通过来提高覆盖率。

“case 关联率”包含有真实函数但因夹具缺失暂不能运行的条款，与“已运行率”“断言完整闭合率”“产品通过率”分别统计。parent、context、withdrawn 定位仍保留在全量分母，不通过重分类移除分母。
