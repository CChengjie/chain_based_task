# AUT 全量运行：已撤销的历史证据

本次 ref-answer / B 完整运行因共享 case 顺序污染而中断：停止数据库后，恢复步骤排在多个需要健康数据库的 case 之后。**此证据已 superseded，不能据此作最终产品失败结论。**

两次运行均通过正常 SIGTERM 中止，退出码 143；仅由自身 runner 清理自身 Docker 项目，原始日志及断言证据保留。

| Snapshot | 中断时断言数 | 原始状态计数（不是产品结论） |
|---|---:|---|
| reference | 1116 | {"PASS": 535, "FAIL": 225, "SKIPPED": 355, "ERROR": 1} |
| B | 1116 | {"PASS": 365, "FAIL": 312, "SKIPPED": 438, "ERROR": 1} |

输入定义指纹见 `AUT-runtime-verification-inputs.json`；详细历史记录见 `AUT-runtime-verification-superseded-fullrun.json`。修复顺序后，应针对受影响链及新增 adapters 重新验证。
