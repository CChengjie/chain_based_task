# FED-CURRENT-PUBLISHED-FALLBACK-030

补充文件：`specification-first/episodes/C311-REF-SYS/R/work-order.md` 13.28(b,c)、13.30，以及继承的 FND 12.18。关联 DAG 节点为 `SYS-CONTENT-ENGLISH-FALLBACK` / `FND-PUBLIC-LANGUAGE-FALLBACK`；具体 case 为 `cov90-sys-catalogue-fallback`，断言为 `cov90.fnd.fallback.english`、`cov90.sys.fallback.english`。

SYS 13.30 明确公共帮助读取必须使用当前已发布状态；13.28 要求缺少所选语言正文时回退到英文，并标明 `content_language=EN`。FND 的 catalogue 初始化内容要求仍由初始化/未修改的帮助内容 case 验证。前序合法的帮助发布测试可修改英文正文，因此该回退 case 不能将历史初始化英文正文继续当作当前发布正文。

测试先读取同一 help key 的当前 `language=EN` 公共响应，再读取已确认目录中没有 VI 正文的 `language=VI` 响应。保留 HTTP 200、所选语言 VI、实际正文语言 EN 检查，增加与当前英文响应的正文、help key、context key、发布 version 相等关系，并要求英文基线自身 `language=EN`、`content_language=EN`。正文通过类型绑定比较，不能通过把文本插入 jq 程序绕过断言。缺少基线证据时不记 PASS。

未减少断言，也未将失败改成跳过；历史 seed 正文对修改后的发布状态已不适用，新的期望直接来自规范规定的当前发布状态。
