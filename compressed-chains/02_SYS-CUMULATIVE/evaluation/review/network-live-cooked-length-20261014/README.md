# Linux 实时 cooked capture 的长度语义

本实验只创建独立 Python 容器，在其 loopback 发送固定 `X` 字节，不访问候选产品或外部服务。每种过滤器独立发送 1 MiB。原始 PCAP 仅在私有临时目录中解析，随后删除；保留的数据只有包头计数、采集统计和可重现实验脚本。所有实验容器已清理。

`ip and tcp and len >= ip[2:2] + 20` 实时捕获为 0；`ip and tcp and len >= ip[2:2]` 捕获 112 包。实际保存的 SLL2 帧中 `original` 为 IPv4 `ip_total + 20`。这证明实时 Linux BPF 的 `len` 与离线 PCAP 帧长度不能直接混用。

v3 将离线 SLL2 长度守卫用于实时内核，导致本应过滤的普通 ACK/GRO 数据仍进入采集。其 1 MiB 样本已观察到这种行为；先前 128 MiB 测试因而丢包。后续修复必须使用网络层长度并保留非法尝试、异常 IP/TCP 头及丢包错误检查；此实验本身不认证 Contract。
