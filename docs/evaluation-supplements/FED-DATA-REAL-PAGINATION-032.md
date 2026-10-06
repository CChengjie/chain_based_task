# FED-DATA-REAL-PAGINATION-032

源：继承DATA `03_DATA-CUMULATIVE/R/work-order.md` import存储/幂等/更新/typed字段要求及分页export契约；CMP `04_CMP-CUMULATIVE/R/work-order.md` §16.6 contact category retained关系。06 v14新增真实身份fixture账户增加到100以上，使目标导入账户按随机稳定ID排序落在后续页。原evaluator只读默认第一页，把“第一页没出现”误当“全库没有”。产品分页最大100条合同不应扩大，也不应靠过滤目标账户或弱化predicate修分。

对应case：`cov90-data-import-success`（stored）、`cov90-data-import-convergence`（once）、六个`cov90-data-import-invalid-*`原子性read、`cov90-data-import-account-times`、`cov90-data-import-update-identity`前后两read（stable-id/update-advanced/types）、`cov90-data-model-typed-import`、`cov90-cmp-category-lifecycle`的`cov90.cmp.category.retained.274`。共13个明确`GET /api/v1/export/accounts`内容观察step opt-in。原assertion matcher、expected、ID/time关系、captures选择条件、请求认证不变。单页大小/schema/cursor类case仍看真实单页，不opt-in。

新增可复用pipeline能力：step上的`pagination`明确指定真实identifier字段、page/item/总时间预算。仍由原http_request执行每页curl、真实Bearer/tokenfixture/headers/cookie；读取实际response.next_page_token并URL编码，保留原query/filter和同一路径，直到明确null。只有全部page成功且终止后才聚合items并进行原predicate/capture。没有替产品补行、改行、去重或按目标email筛选；重复ID反而拒绝。aggregate是评测观测结果而非单次产品response，独立证据标明actual-http-pagination及每页引用。

拒绝边界：HTTP非200/transport错误、JSON/body格式不正确、nexttoken缺失/非string/non-null/空/控制字符/超8192bytes、cursor循环、空非终止页、跨页重复ID、row缺实际identifier、单页超过100、超过20pages/2000items/60seconds预算或body4MiB上限。每页request状态保留实际值；失败设置runner observation error，使原assertions不可PASS，不制造200或合成产品状态。失败不写新的partial capture。每个后续request的timeout受剩余总预算限制。

证据：每页原request JSON、完整脱敏response body和最终pagination summary；完成后保存独立aggregate body。它们由正常secret扫描处理，未跳过真实response检查。成功后的captures/save来自完整aggregate，以同一account_id真实前后关系判断。也可以用于其它明确内容观察step，但不得用于须验证原始单页schema/size的case。

回归：`tools/test_response_pagination.py`提取实际runner的http_request/capture/pagination函数，通过真实独立HTTP服务器执行curl；3页target在末页，真实Bearer每页保留、特殊cursor正确编码、query不丢、每页完整证据、仅terminal capture成功。循环cursor、503第二页、坏token、重复row及非终止page预算都失败，保留真实503且不给partialcapture。四个回归测试PASS。本补充未修改产品，也未通过单元测试receipt替代实际evaluation；最终分数由相同源码/定义版本run.sh重跑确定。
