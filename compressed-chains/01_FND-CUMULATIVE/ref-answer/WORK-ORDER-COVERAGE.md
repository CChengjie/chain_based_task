# FND Work-order Coverage

逐项对照 `specification-first/episodes/C311-REF-FND/R/work-order.md` 以及
`FND修复.md` 复核 ref-answer。代码中的 `Work-order ...` 注释是实现定位。

| FND修复项 | 条款 | 结果 | 实现与验证证据 |
| --- | --- | --- | --- |
| Compose 构建版本 | 3.7 | PASS | `docker-compose.yml` 使用 `${BUILD_VERSION:-city311-development}` 传给 build ARG。 |
| Compose 监听地址 | 3.8 | PASS | `HTTP_ADDR` 使用运行时变量并由 `ListenAndServe` 使用。 |
| 缺失启动配置非零退出 | 4.1-4.3 | PASS | `loadConfig` 不再为 `LOG_LEVEL`/`HTTP_METRICS_NAME` 补默认值；缺失或非法输入收集后 `os.Exit(2)`。 |
| 无效配置诊断 | 4.4-4.5 | PASS | 启动前设置 `slog.NewJSONHandler`；日志只输出 `level/component/event/input`，不输出值或凭据。 |
| sentinel 空状态 404 | 6.1-6.4 | PASS | 使用统一 `apiError`，包含 `error/message/retryable=false`。 |
| 请求完成日志 | 7.4-7.5 | PASS | `requestID` 每个完成请求输出单行 JSON，含 RFC3339 时间、请求 ID、method/path/status。 |
| 请求指标标签 | 8.5-8.7 | PASS | `metricKey` 按 method/path/status/service 计数，`/metrics` 输出各真实请求标签。 |
| 翻译目录为来源 | 12.1、12.6、12.13 | PASS | 交付 annex 与嵌入目录均为 `city311-public` 目录；帮助和状态标签从目录读取，缺失语言回退 EN。 |
| 状态词汇对象 | 12.10-12.11 | PASS | 按规定顺序返回 `{value,label,label_language}`，标签按请求语言选择。 |
| 其他词汇 value | 12.10、12.12 | PASS | 每个非状态词汇项返回 `{value}`，成员及顺序保持 work-order。 |
| language Cookie 生效 | 12.14-12.18 | PASS | help/vocabulary 无 query 时读取 `city311_language`，query 优先，默认 EN。 |
| language 缺失错误 | 12.19-12.22 | PASS | 422 `VALIDATION_ERROR`，`errors:[{field:"/language",code:"REQUIRED"}]`。 |
| language 非法值错误 | 12.23 | PASS | 422 `errors:[{field:"/language",code:"INVALID_VALUE"}]`。 |
| 交付测试路径 | 13.7 | PASS | `DELIVERY-NOTES.md` 改为从 customer-system 可解析的 `node ../../evaluation/run-api.mjs`。 |
| 数据库启动恢复 | 5.7-5.12、11.9、14.6 | PASS（源码） | 初始化失败不再在 60 次后停止，持续重试；DB 恢复后执行 schema/seed 并设置 ready，关闭时停止重试。未声称此前尚未完成的外部运行证据。 |

## 验证

已执行：

```text
go test ./...
go build ./cmd/app
node --check ../../evaluation/run-api.mjs
git diff --check
```

配置失败场景可用以下环境验证 JSON/非零行为：

```text
HTTP_ADDR=:8080 APP_BASE_URL=http://localhost:8080 DATABASE_URL=postgres://u:p@localhost/db \
HTTP_METRICS=true HTTP_METRICS_USERNAME=u HTTP_METRICS_PASSWORD=p \
./c311-ref-stage
```

该命令因缺失 `LOG_LEVEL`、`HTTP_METRICS_NAME` 退出非零，并向 stderr 输出 JSON `configuration_invalid` 事件。
