from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'REQUIREMENTS.json').read_text())
# Evidence is scoped to actual executions; source review is explicitly distinct.
sections={
1:('Dockerfile; docker-compose.yml; annexes/; retained cmd/app/sys_*','源码核对及 test-results/build-start.log：从交付源码构建成功；go-postgres.log：既有 Go 回归通过','未穷举所有旧接口组合'),
2:('cmd/app/main.go; sys_storage.go; data_gateway.go; fnd_runtime.go','源码安全边界核对；go-postgres.log（SYS 安全、权限、会话、邮件及事务测试）通过','未对所有可能输入做泄漏穷举'),
3:('cmd/app/data_store.go: validateDATAConfig; 12_sys_config.go; docker-compose.yml','test-results/config.log：22 个必填缺省及 4 个畸形新增配置进程检查通过','旧可选兼容输入继续使用原缺省语义；不宣称它们为必填'),
4:('cmd/app/data_store.go; data_repository.go; sys_storage.go; migrations/005_data.sql','go-postgres.log：声明类型、迁移、重复 provisioning、10,000 账户持久化通过；live.log：10 模型管理边界通过','未为每个旧写接口逐字段注入全部错误类型'),
5:('cmd/app/sys_storage.go; data_import.go; data_repository.go','go-postgres.log：强制 SQL 失败回滚及导入原子性通过；live.log/lifecycle.log：无部分账户、数据库停机回滚通过','未模拟磁盘硬故障或进程恰在 COMMIT 时被杀'),
6:('cmd/app/data_lists.go; data_gateway.go; sys_content.go; sys_federation.go','data_test.go 与 live.log：过滤、分页范围、错误 token、版本拒绝及两并发写一成功一冲突通过','旧技术兼容接口的所有可修改资源未逐一执行并发矩阵'),
7:('cmd/app/data_import.go; data_gateway.go; sys_mail.go','live.log：202、完成结果、他人403；lifecycle.log：操作跨重启持久化通过','邮件操作投影未独立逐状态断言；邮件旧生命周期回归已通过'),
8:('cmd/app/data_gateway.go; main.go; data_routes.json','live.log：五个未服务根404、401/403及公共文档通过；Go 旧错误边界测试通过','未逐个方法遍历全部旧路由的错误响应'),
9:('cmd/app/data_gateway.go; data_boundary.go; sys_federation.go; sys_session.go','live.log：CSRF缺失/跨会话、origin、预检、60/min与健康豁免通过；Go签名SAML相关性测试通过','未用真实浏览器完成 City OIDC/SAML 登录；签名协议使用本地测试发行方验证'),
10:('cmd/app/data_store.go; sys_storage.go; data_lists.go','live.log：事件ID不重复、末尾游标读取下一提交；lifecycle.log：事件游标跨重启；事务回滚Go测试通过','未为每种模型分别执行创建/更新/删除三种路径'),
11:('cmd/app/data_boundary.go; data_gateway.go','data_test.go/live.log：无效签名、±301秒、并发重放、拒绝收据保留、隐藏body通过','未执行恰好±300秒的网络边界（源码使用严格大于300拒绝）'),
12:('cmd/app/data_boundary.go; data_store.go; data_bearer_test.go','live.log：真实City token、立即撤销与恢复通过；Go测试：签名/issuer/audience/expiry、未知/撤销client及scope交集通过','expiry使用真实签名的过期样本，未等待City token自然过期300秒'),
13:('cmd/app/data_boundary.go; data_lists.go','live.log：真实bearer全账户导出、精确字段集合、分页无重复、限流通过；Go测试：audit导出快照不包含自身审计通过','未对所有updated_since时区组合做动态遍历'),
14:('cmd/app/data_import.go; data_test.go','live.log/cli-live.log：原子失败、重复收敛、无重复记录、CLI同校验通过；go-postgres.log：10000成功，10001拒绝通过','live.log已执行导入居民经City STARTTLS邮件、密码重置及本地登录；未等待15分钟自然失效'),
15:('cmd/app/data_cli.go; data_connection.go','cli-live.log：真实镜像导入、收敛、在线刷新、重复拒绝；lifecycle.log：导出JSON、无监听冲突、失败stderr非零通过','未在CLI运行过程中模拟进程强杀'),
16:('tools/generate_docs.py; cmd/app/data_routes.json; data_gateway.go','docs.log：生成两次逐字节相同；live.log：实际GET /api/docs响应稳定','旧接口请求/响应描述为概要，尚未逐字段对所有旧接口核验；部分旧路由方法元数据由源码提取'),
17:('DELIVERY-NOTES.md; REQUIREMENTS.md; test-results/','静态核对：唯一yaml块、规定顶层键、存在的条款引用、真实启动与测试命令','无额外动态验证（声明结构检查见 delivery-review.log）'),
18:('docker-compose.yml; sys_mail.go; data_boundary.go; tests/data_lifecycle.py','build-start.log/city-start.log：隔离部署；lifecycle.log：PostgreSQL恢复在120秒内；live.log：City token与签名输入通过','City浏览器回调端口仍是供方18080；本地隔离28083未更改原始City realm，因此未执行真实浏览器回调'),
}
for row in rows:
 key,requirement=row[:2];source,number=key.split(':',1);m=re.match(r'(\d+)\.(\d+)',number);section=int(m[1]);clause=m.group(0)
 if source=='R/work-order.md':impl,result,remaining=sections[section]
 elif source.endswith('integration-boundary.md'):
  choice={1:1,2:13,3:13,4:11,5:11,6:11,7:6,8:14,9:12}[section];impl,result,remaining=sections[choice]
  if section in [2,3]:result+='；字段表逐行对应 accountExport/auditExport 投影'
  if section==7:result+='；各字段/排序白名单见五个 listSpec，运算符共享同一解析器'
  if section==8:result+='；各字段约束见 executeImport，输入最多10000条'
 else:
  impl='cmd/app/sys_audit.go: writeCSV/auditItems; annexes/export-schemas.md'
  result='live.log：两个CSV精确列头、CRLF及无BOM通过；Go旧审计/导出回归通过；源码核对json.Marshal字典序和稳定行排序'
  remaining='未在真实CSV输出中逐种特殊字符枚举RFC4180转义'
 if 'Withdrawn' in requirement:impl='不适用：2026.3已撤销';result='未实现模型变更接口，符合本轮排除范围';remaining='无（撤销项）'
 if source=='R/work-order.md' and section==18 and clause not in ['18.9']:
  result='执行框架约束：'+result
 if source=='R/work-order.md' and clause=='2.11':result='TestSYSProvisionedRecordsKeepIdentityValuesAndTimes真实PostgreSQL通过；lifecycle.log重启/重建后的记录逐项比较通过';remaining='无新增已知问题'
 if source=='R/work-order.md' and clause=='6.29':result='TestSYSContentVersionAndPermissionFailuresDoNotMutate、TestDataGatewayCSRFAndVersion：未加引号及弱ETag返回428，过期版本409通过';remaining='无新增已知问题'
 row[2:]=[impl,result,remaining]
(root/'REQUIREMENTS.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
intro='''# DATA 逐项需求对照表

本表在实施前建立，最终逐行回填。覆盖工作单、集成边界、CSV 规范的编号条款、字母子项及带字段键的表格行。条款原文以工作区 R/ 和 annexes/ 为准。每行分别给出实现位置、实际验证和未验证范围，**源码核对不等于动态证明全部要求**。测试日志中的 PASS 只适用于对应断言；所有 Go 构建和测试均在 Docker 内串行执行。

主要决策：沿用兼容表并在同一事务写入声明模型表；HTTP响应在提交后释放；数据库advisory lock协调HTTP/worker/CLI；随机持久化快照游标；事件末尾游标保存日志位置；CLI以部署操作员持有数据库配置为授权边界。没有实现已撤销的模型变更，也没有增加将来业务实体。

明确限制：旧技术兼容接口仍有未逐字段审计的表示与并发要求；生成文档对这些接口采用概要，未验证所有请求/响应字段；游标无自动过期清理。真实City浏览器OIDC/SAML回调因供方固定18080与隔离应用28083不同，未实际执行（已执行本地签名协议测试）。这些限制不以“全部完成”覆盖。

|条款/表格键|要求|实现位置|验证方式及实际结果|未验证部分/限制|
|---|---|---|---|---|
'''
(root/'REQUIREMENTS.md').write_text(intro+''.join('|'+ '|'.join(str(x).replace('|',';').replace('\n',' ') for x in row)+'|\n' for row in rows))
