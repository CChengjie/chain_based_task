# 01 ref-answer 与 evaluation 验收记录

本轮以 `R/work-order.md` 为准，修改 ref-answer、Contract DAG 和 evaluation。B、work-order、其他阶段及旧证据没有作为修复对象；本轮使用独立 candidate 入口，未要求 release 通过。

## 产品修复

- 迁移 SQL 收敛到可嵌入的单一来源，启动依次迁移和预置，然后开放健康状态。
- 新帮助记录从交付翻译附件生成，重复启动不覆盖已有记录；公共帮助响应使用数据库存储内容，兼容原有 EN 文本记录。
- 启动和数据库操作使用可取消 context；readiness 与数据库错误状态同步访问。
- 关闭保留在途请求宽限，整体控制在 10 秒预算内，数据库关闭有界。
- 产品回归测试、交付说明及关联旧说明同步更新。回归验证方法及红绿证据详见 [product-validation.md](product-validation.md)。

## 评测与映射修复

DAG Pipeline 重建为 51 个验收义务、107 个观察项；1.3、1.9、4.7 保留为非强制来源条款。YAML alias 已消除，普通日志保密条款引用已修正。审计无错误、无警告。

执行检查涵盖八项配置的缺失/空值/格式/边界、默认与覆盖版本真实构建、八个帮助键 × EN/ES/VI、精确词汇、语言优先级、请求 ID、完成日志、指标、数据库故障恢复、发现式持久化、空库健康期限、关闭在途请求及被动网络观察。受控 Go Docker 测试保存依赖准备和测试日志；不在宿主机执行候选声明的 shell。

新增反例发现并修复了文本 matcher 未展开运行时绑定导致的假通过。修复前后采用同一构建版本泄露变体对照，详见 [text-matcher-correction.md](text-matcher-correction.md)。

## 认证边界

最终覆盖配置为 **27 active、22 partial、2 deferred**。active 包含 62 个完整认证观察项。正式满分仅代表这 27 个 Contract 通过；不表示其余 24 个已经完整验证。

当前主要缺口：交付树/构建来源的完整审计、全部迁移与产品表记录验证、预置完成前的健康屏障、启动最初阶段的出站连接捕获、全部 API 错误与保密分支、指标标签基数、缺译状态标签以及交付声明语义。已完成观察但尚缺针对性反例的节点也保持 partial。逐条理由见 [coverage-inventory.json](coverage-inventory.json) 和最终 work-order 验证记录。

数据库持久化探针通过 PostgreSQL catalog 发现关系，不固定 ref-answer 的表名；reference 和另一种 JSONB/表结构均通过，覆盖范围仍是可无歧义发现的帮助记录。独立 Go 实现完整旧运行的唯一问题是已修复的网络探针基础设施限制；修复后的空库/网络补充检查 7/7 通过。数据库布局无法解释、捕获权限不足、构建依赖不可用都不能判作产品 PASS。

## 证据说明

用例库存为 976 个断言；完整 summary 另含 3 个运行控制断言，共 979 个适用断言。matcher 夹具通过不等于行为认证；真实源码反例必须产生针对产品缺陷的失败。旧 CFG/INFRA/NOT_CERTIFIED 结果均保留并与有效反例区分。不同运行版本的反例来源按其原始指纹披露。

最终两次完整运行均为 **PASS**，正式与诊断分数均为 **100/100**，**979/979** 个适用断言通过，**27/27 active Contract** 通过。输入指纹、分数、Contract 状态、逐断言状态和候选源码均一致；容器清理成功。结果见 [acceptance.json](acceptance.json)。逐条验证见 [work-order-verification.md](work-order-verification.md)，校准见 [calibration.json](calibration.json)。被作者停止的预检查不作为产品失败或完整验收证据。
