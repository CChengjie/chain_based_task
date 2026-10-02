# CASE90 实际诊断结果

这是代表场景诊断，不是全量 reference/B 校准。计数为真实断言观察，包含启动控制；未选测试不计通过。

| 节点 | 诊断 case | ref PASS / FAIL / SKIPPED | B PASS / FAIL / SKIPPED |
| --- | --- | --- | --- |
| DATA | 21 | 68 / 12 / 24 | 62 / 18 / 24 |
| CMP | 20 | 42 / 32 / 1 | 51 / 23 / 1 |
| AUT | 21 | 111 / 37 / 41 | 83 / 36 / 70 |

三个节点均没有 ERROR 断言。原始运行的聚合 CONFIG_ERROR 保留；已用修复后的聚合器离线重汇总，补充的只有未选嵌套断言的 NOT_EVALUATED 声明。选中断言全部有原始记录，未修改 PASS/FAIL/SKIPPED。

实际产品运行绑定 v3。随后只修未选声明、聚合处理和来源关联顺序，未再次发出产品请求；文件字节指纹有差异，不能冒充最新定义的完整校准。派生报告分别保存原始运行、原始断言及聚合修复指纹。构建稳定性证据见 canonical-build-verification.json；最终配置与直接 case 率另见 [summary.md](summary.md)。

参照实现仍有业务断言失败；缺 City SMTP/身份等夹具的场景保留跳过或阻塞。没有据此宣称完整需求通过率。运行顺序/网络/真实监听/数据库恢复/TERM 观察已通过受影响场景诊断，自有实验资源已清理。

详细证据：
- [DATA 实际运行](DATA-runtime-verification.md)：原始失败、阻塞、指纹与派生结果链接。
- [CMP 实际运行](CMP-runtime-verification.md)：原始失败、阻塞、指纹与派生结果链接。
- [AUT 实际运行](AUT-runtime-verification.md)：原始失败、阻塞、指纹与派生结果链接。
