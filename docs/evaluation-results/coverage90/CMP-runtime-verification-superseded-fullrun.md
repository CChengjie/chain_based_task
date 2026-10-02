# CMP：中断的旧版运行证据

两次旧版全量运行均因发现 evaluator 状态污染而主动中断（原始 shell exit 143），证据保留，但不能用于判断产品完整通过率。没有生成完整 summary。

| 候选 | 原始断言状态计数 | 注册 case / 已观察 case / 未观察 case |
| --- | --- | --- |
| reference | {"PASS": 439, "FAIL": 437, "SKIPPED": 12, "ERROR": 1} | 625 / 194 / 431 |
| B | {"PASS": 221, "FAIL": 477, "SKIPPED": 190, "ERROR": 1} | 625 / 194 / 431 |

未观察的 case 不算通过。FAIL、ERROR、SKIPPED 计数来自中断的原始断言，可能受到数据库停机和启动变体网络错误影响，不能直接解释为产品缺陷。

发现并修复的评测问题：

- 数据库停机与恢复 case 被正常数据库测试隔开，导致后续状态污染。
- 替代监听地址的启动变体未应用 owned Compose 转换，网络命名不一致，启动失败。
- 启动失败后默认运行状态与零退出码造成 listener 假通过；改为独立观察 HTTP 响应，503 可证明监听存在，200 就绪另行判断。

仅按两个 run 的 exact Compose project 标签完成清理：每个 2 个容器、3 个网络；reference 3 个 volume，B 2 个 volume。所有清理命令 exit 0，未触及其他项目。

启动/筛选 authoring 回归检查 5 项通过；最终定义安装与明确标注非完整证据的诊断子集由主任务完成。本文件保留中断记录，不能替代更新后的全量结果。

- reference 原始证据：[20261002091812-95479-311187772-candidate](../../../compressed-chains/04_CMP-CUMULATIVE/evaluation/evidence/20261002091812-95479-311187772-candidate/assertions.jsonl)
- B 原始证据：[20261002091948-1888-1375812668-candidate](../../../compressed-chains/04_CMP-CUMULATIVE/evaluation/evidence/20261002091948-1888-1375812668-candidate/assertions.jsonl)
