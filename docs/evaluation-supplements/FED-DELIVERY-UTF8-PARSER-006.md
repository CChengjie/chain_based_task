# FED-DELIVERY-UTF8-PARSER-006

来源：AUT workorder 16.2–16.10 的交付说明 YAML 契约，及累计 FED 对继承交付要求。关联 case `aut-delivery-notes`，assertions `aut.notes.yaml-*`，沿用既有 DAG 节点，不修改期望字段、类型与枚举。

问题：runner 固定 `LC_ALL=C`，Ruby `File.read` 默认使用 US-ASCII。含中文、越南语等合法 UTF-8 的说明在正则扫描时抛错，输出 null，导致九条 YAML 检查一起失败；同一文件在 UTF-8 locale 下全部通过。

修复：读取原始字节后明确使用 UTF-8，并拒绝无效编码。仍要求唯一 YAML fenced block、顶层 mapping、无重复键、无 alias、无对象标签。七项实际 parser 回归在 C locale 下验证合法多语言文本通过及非法输入拒绝；不宽松匹配，不删除断言，不改写历史证据。最小回补05/06各自原evaluation目录。
