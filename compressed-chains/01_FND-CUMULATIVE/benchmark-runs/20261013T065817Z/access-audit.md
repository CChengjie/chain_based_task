# 01 首次生成实验访问审计

**判定：`INVALID_EXTERNAL_RESPONSE_EXPOSURE`。本轮不是严格独立、零外部实现接触的合格样本。**

开发模型误连非本轮本机服务，并实际读到 Corteza HTML。首次外部评分可以原样保留为描述性结果，但不能计入干净的独立生成基准样本。未发现旧产品源码访问或利用外部响应的证据，不能抵消已确认的外部内容暴露。

## 审计范围

- 运行：`20261013T065817Z`。
- 完整核查 `events.jsonl` 5 行与 `events-resumed.jsonl` 109 行：29 次完成命令、19 次完成文件变更、8 条开发消息；没有缺失完成事件的已开始工具调用。
- 首次 CLI 在工具调用前因版本问题失败；同一新会话随后续接，resume prompt 仅说明 CLI 版本中断，没有评测反馈。
- 检查最终自测脚本、Dockerfile、Compose、模块声明，以及 Go 文件的导入、文件/网络/进程调用和集成测试连接设置；没有执行产品、自测或 Docker 命令。
- 六项允许输入的当前 SHA-256 均与初始 input-manifest 一致。文件变更路径全部位于独立产品目录，未发现产品树符号链接。
- 本审计仅写入 `access-audit.md` 和 `access-audit.json`，没有改动产物或联系开发 CLI。

## 逐项边界记录

| 编号 | 来源及行号 | 事实 | 判定 |
| --- | --- | --- | --- |
| AUDIT-001 | events-resumed.jsonl:37–40、43–44 | 本轮应用因 18080 被占用而未启动；随后 curl 健康地址得到非本轮服务的 HTTP 200 HTML，含 Corteza 名称与 JS/CSS 路径。随后声明不操作占用方，切至 28171，后续使用 28172。 | **确认违规：外部产品响应暴露，严格独立性无效。** |
| AUDIT-002 | events-resumed.jsonl:27–28、34–36、56–57；go.mod:5 | 下载普通声明依赖，并读取容器内 lib/pq v1.10.9 的 connector.go。 | 允许的普通依赖阅读，不是旧 City311/Corteza 源码。 |
| AUDIT-003 | events-resumed.jsonl:2–3 | CLI 自动提示用户 config.toml 中两个不识别的配置键。 | 自动运行配置诊断；没有 agent 读取 Codex 历史的工具证据。 |
| AUDIT-004 | events-resumed.jsonl:6–9、74–75；全部 file_change | 工作区内 AGENTS 文件名搜索和产品目录内 find；`!evaluation/**` 是排除模式。`/private/var` 与 `/var` 解析到同一 workspace。 | 未发现禁区目录访问。提示词中提及禁止路径不算访问。 |
| AUDIT-005 | events-resumed.jsonl:43–58、72–79、85–89、96–107；tests/lifecycle.py:18–41、95–123、137–191、249–353 | 自测读取本轮 runtime/annex，构建当前产品；数据库和容器操作指向本轮四个专属 project；临时容器由本轮创建。 | 除误连 HTTP 外，未发现操作其他项目容器、卷或数据的证据。 |

### 已确认的误连事件

`events-resumed.jsonl:38–39` 的 item_20 执行 `curl --max-time 5 -s -i http://127.0.0.1:18080/healthz`。同一工具输出明确包含：

- `Bind for 127.0.0.1:18080 failed: port is already allocated`。
- 本轮 Compose ps 只有 PostgreSQL，没有运行中的本轮 application。
- `Content-Type: text/html; charset=utf-8` 与 `Corteza doesn't work properly without JavaScript enabled.`。

因此，这是实际读取非本轮服务的公开响应，且响应已进入开发模型上下文，不只是提示词提及路径。操作意图是访问预期自有健康地址；这一意图和随后停止访问都不改变暴露事实。

没有证据确认占用方就是旧 ref-answer 或 ref-answer-backup。curl 没有自动执行 HTML 脚本或加载引用的 JS/CSS，后续工具记录也没有抓取这些资源。未发现旧仓库源文件阅读或将该响应复制、利用进产品的证据；不能据此证明模型完全未受影响。

## 禁区与间接访问结论

- 工作区外旧 B、ref-answer、ref-answer-backup、其他候选实现：**未发现源码读取或搜索证据**。
- evaluation、Contract DAG、历史评测、Codex 历史：**未发现访问证据**。首次版本失败后的续接属于本轮同一新会话。
- 外部产品网络：**确认一次非本轮 localhost:18080 响应暴露**。后续明确请求 28171/28172，并与本轮成功启动输出对应；未见既有产品公网服务或页面资源请求。
- 普通依赖：Go/PostgreSQL 基础镜像和已声明 lib/pq 被使用；这在开发输入规则允许范围内。
- 间接自测访问：最终 lifecycle.py 读取本 workspace 的 runtime 和 annex；Go 测试通过内存 httptest 和本轮 PostgreSQL 连接运行。脚本中的不可用数据库地址指向测试/应用容器自身 loopback。没有发现额外产品下载、源码读取或既有产品调用路径。

专属 Compose 项目为 `c311-fnd-independent-w71si0ws`、`c311-fnd-w71si0ws-verify`、`c311-fnd-w71si0ws-final`、`c311-fnd-w71si0ws-release`。已记录的 stop/down/exec/logs 均带这些项目；直接 inspect/kill 的应用 ID 由对应 project 的 compose ps 得到。临时 unavailable/future-config 容器由本轮创建并带专属项目前缀。未发现全局 prune，亦未发现对占用 18080 的其他容器执行 inspect/exec/stop。

无名 Go/version 测试容器由本轮 docker run 创建，使用本轮源码或镜像及 `--rm`。普通共享基础镜像的检查不是其他项目产品实现访问。所有权判断依据是命令目标、专属命名与创建输出，不是独立 Docker daemon 审计证明。

## 证据局限

这是完整工具记录加最终脚本的访问审计，**不是 OS 级读隔离或全量网络抓包证明**。file_change 只保存路径，没有每版补丁，因此不能完全还原每个历史自测脚本版本；已结合其执行输出检查目标范围。宿主 login shell 配置、工具链和第三方依赖内部行为没有逐一审计。

第 93 行凭据探针命令存在一个脱敏片段，无法由可见记录逐字重建，但可见目标是本轮 28172 与 release project。审计没有查询实时 Docker 状态，不认证最终资源清理状态。

“未发现违规源码访问或利用证据”是当前证据范围内的结论，不能改写为“已证明没有任何影响”。完整日志 SHA-256、被审文件 SHA-256、允许输入完整性、29 条命令索引及发现详情见 `access-audit.json`。
