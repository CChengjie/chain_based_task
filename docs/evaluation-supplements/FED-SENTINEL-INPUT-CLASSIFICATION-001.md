# FED-SENTINEL-INPUT-CLASSIFICATION-001

## 对应范围

补充 06 FED evaluator 的运行期凭据泄漏检查（`evaluation/run.sh` 的 `sentinel-leak` 全局门禁）。不新增或放宽产品 workorder 中的凭据保密要求。

## 问题与判断

上一轮 `20261003164338-66933-55469752-candidate` 报告 8 次 raw hit，并按原规则正式 HARD_FAIL；历史证据不重新评分。旧扫描没有记录命中文件名，工作目录清理后无法证明那 8 次的实际来源。

代码检查发现：启动配置变体会生成 `startup-variant-N-owned.json`，它是 evaluator 将自身生成的四种凭据传给 Docker 的中间输入。旧扫描排除了原始、最终与 effective compose，却遗漏该中间文件。两个此类文件包含四种值即可产生 8 次命中；这只是可复现的缺陷解释，不能冒充历史来源证明。

## 本次实现

扫描器只对工作目录直属的上述输入文件做分类，记录相对路径、值的 SHA-256 和 `owned_input_hits`。其他现有明确输入仍保留原分类。产品日志、HTTP 响应、请求证据及发布目录中的同名文件仍触发泄漏门禁。新增 `hits` 元数据帮助定位后续真实命中，不输出凭据原文。

## 验证

`evaluation/tools/test_sentinel_scan.py`：两个 owned compose 文件的 8 次匹配被记录为输入；日志、响应、请求体、嵌套同名文件及发布目录同名文件的 5 次匹配仍计为泄漏。正式新评分必须来自重新执行，不能改写原评分。

2026-10-04：报告阶段不再用v1摘要覆盖v2分类，保留`hits`、`owned_input_hits`及路径证据，并追加`rendered_report_hit_count`；产品泄漏与报告泄漏仍触发原硬失败门禁。
