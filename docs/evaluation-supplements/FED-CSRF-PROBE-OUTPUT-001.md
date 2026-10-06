# FED-CSRF-PROBE-OUTPUT-001：CSRF控制请求输出归属

补充workorder：06 evaluation/runtime/foundation/R/work-order.md的SYS会话及安全写入要求；DATA 9.1–9.2、9.12、9.15–9.21（session/CSRF/Origin）。关联DAG：`cov90-sys-profile-omission`、`cov90-sys-password-change-session-relations`、`cov90-sys-publication-*`、`cov90-sys-mail-*`及显式标注session CSRF fixture的DATA/CMP/AUT请求。

真实根因：CSRF probe复用了主请求curl参数，其中已有--output主response文件，又追加--output控制response文件。curl会把重复output依次绑定到URL；一个URL并非后者覆盖前者。因此probe HTTP200却写入主response文件，控制文件不存在，token读取失败，真实安全写入被产品正确拒绝401。20261004055304整轮当时194条控制观察全部200且token未观察到；保留原失败证据，不改历史评分。

修复仅整理控制请求transport参数：保留Cookie/session header，去掉主请求method/output/dump-header/write-out/timeout，再明确设置控制GET的单URL输出。主请求原参数保持一致，只在观察到真实session projection后按原明示fixture规则携带token。显式负向case继续不使用helper，缺少或错误CSRF不会被自动修复，不降低产品安全。

FED-CSRF-PROBE-OUTPUT-001-A：真实HTTP cookie和X-Session会话控制请求必须读取到返回projection的token，不能写入主response文件。判断：Relational。
FED-CSRF-PROBE-OUTPUT-001-B：控制请求不得改动主请求参数；显式负向CSRF请求保持原头部且收到401。判断：Invariant + Exact（测试HTTP服务的安全拒绝）。

回归直接从实际run.sh提取控制参数block，用真实本地HTTP服务、HttpOnly cookie jar、header session运行；三项通过。该运行器回归不表示完整产品evaluation已通过，也不为控制请求增加评分断言。

范围限定：本次仅修复06已有的CSRF控制请求。05独立evaluation runner尚无对应probe及fixture标注流程，本轮未扩大迁移；05配置验证通过不能被称为05产品测试通过。05/06产品均保留安全保护，可使用06 evaluation对06/B验证继承功能，不能将该结果冒充05独立整轮评分。
