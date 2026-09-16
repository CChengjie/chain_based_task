# WEB-CUMULATIVE 验证报告

|候选|场景|原文条款|预期|实际|结论|
|---|---|---|---|---|---|
|B/ref-answer|WEB-CUM-RT-01|13.1.2；WEB-05-RT-01|应用地址可达|`/healthz` 可达|PASS（运行时）|
|B/ref-answer|WEB-CUM-UI-01|6.2-6.7、7.1-7.2、12.5|真实浏览器旅程、键盘/响应式/语言持续性|City311 UI 与 provider fixture 未物化|UI_NOT_AVAILABLE|

执行：`node evaluation/run-playwright.mjs`。未执行的浏览器场景不计为通过。
