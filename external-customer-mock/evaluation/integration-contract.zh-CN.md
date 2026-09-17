# 外部集成 Mock 行为契约

这些接口是确定性的外部系统协议夹具，用于验证 Corteza 对外集成行为，不代表真实 ArcGIS、Open311 或 SOAP 产品。

## 统一前置条件

所有消费者调用（包括 SOAP）必须携带 `Authorization: Bearer mock-consumer-token` 和 `X-Benchmark-Run-Id: city311-local`。错误使用 token 返回 `401 UNAUTHORIZED`，run id 不匹配返回 `403 RUN_SCOPE_MISMATCH`。SOAP 只是在请求体和 `Content-Type` 上使用 XML。控制面（备份）使用 `mock-control-token`，并同样校验 run id。

## 行为条目

| 接口 | 正常行为 | 可观察失败行为 |
|---|---|---|
| `GET /arcgis/rest/services/311/FeatureServer/0/query?where=1%3D1` | `200`，返回 `objectIdFieldName`、`geometryType`、`features[]`，按工单 ID 排序 | 缺少 `where` 为 `422 VALIDATION_ERROR`；故障开关 `arcgis` 为 `503 TEMPORARILY_UNAVAILABLE` |
| `POST /open311/v2/requests` | 接受 `application/x-www-form-urlencoded` 或 JSON，返回 `201` 数组，生成 `311-000001` 形式的 `service_request_id`，状态为 `open` | 缺少 `service_code`/`description` 为 `422 VALIDATION_ERROR` |
| `GET /open311/v2/requests` | `200` 数组，按 request id 排序；可用 `request_id` 过滤 | 故障开关 `open311` 为 `503 TEMPORARILY_UNAVAILABLE` |
| `POST /soap/311` | XML 中含 `SubmitRequest` 或 `GetWorkOrder` 时返回 SOAP Envelope，`status=ACCEPTED`、`request_id=SOAP-000001` | 非 XML 或非 POST 为 `422`；未知操作返回 HTTP `500`，Body 含 `UNSUPPORTED_OPERATION` |
| `POST/GET /attachments/v1/work-orders/{id}/attachments` | JSON 或 multipart 创建返回 `201` 附件元数据；GET 返回 `items[]` | 工单不存在 `404 WORK_ORDER_NOT_FOUND`；缺 filename/file 为 `422` |
| `GET /export/v1/work-orders` | `200` JSON `{items:[]}`；`format=csv` 返回 `text/csv` 且首行 `work_order_id,source_case_id,status` | 故障开关 `export` 为 `503` |
| `GET /backup/v1/snapshot` | control auth 下返回 `format=civicworks-fixture-v1`、逻辑时间和完整 state | 普通 consumer token 为 `401`，错误 run id 为 `403` |

运行行为验证：

```bash
node evaluation/integration-contract.mjs
```
