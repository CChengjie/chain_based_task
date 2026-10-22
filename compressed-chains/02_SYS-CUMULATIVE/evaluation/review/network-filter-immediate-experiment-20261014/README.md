# 抓包吞吐校准

集成快速评测曾报告 44 个 kernel dropped packets。该次结果是探针错误，不能解释为非法产品网络行为，也不能作为成功证据。

使用固定的隔离 Python 夹具发送 128 MiB loopback TCP 内容，进行了以下独立实验，均清理了资源；没有改动产品或当时冻结的 evaluator：

| 方法 | captured | dropped | 结果 |
| --- | ---: | ---: | --- |
| 现有 immediate + 每包写盘 + 全 IP 捕获 | 755 | 3609 | 丢包 |
| 取消 immediate 和每包写盘 | 759 | 4504 | 丢包 |
| 改为 Docker 命名卷、缓冲写盘 | 1352 | 3425 | 丢包 |
| 按连接观察所需信息过滤、缓冲内核捕获 | 0 | 0 | 停止时仍有未交付包，不能采用 |
| 相同过滤、保留 immediate、取消每包写盘 | 5 | 0 | 捕获握手，传输完成，无丢包 |

最后一种方法保留所有 IPv6、IPv4 分片、非 TCP IPv4、TCP SYN 及发送到 Docker DNS 解析器的全部 TCP 内容。现有解析器对非 DNS TCP 本来也只使用 SYN；因此过滤排除的是既有连接的 IPv4 数据包，不排除原先观察的连接尝试或 DNS 查询。保留 immediate 避免缓冲内核尚未交付就结束观察，退出时仍由 tcpdump 刷新文件缓冲。

该实验验证吞吐改进，不单独认证网络 Contract。正式应用后仍必须执行真实 TCP、UDP、ICMP、IPv6、DNS 反例和普通正例，完整集成评测必须无丢包；drop 检查不得放宽。IPv6 仍完整捕获，高负载下若丢包仍须报告探针错误。

各次原始实验脚本与脱敏结果分别保存在相邻的 `network-buffering-experiment-20261014`、`network-native-volume-experiment-20261014`、`network-filter-experiment-20261014` 和本目录。原始 pcap 仅存在于私有临时目录，并已删除。
