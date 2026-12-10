# Wol Magic fnOS（Home Assistant）

将 **fnOS 网关 `fnos_tw03`（远程WOL唤醒）** 中的 PC 设备接入 Home Assistant，作为 **开关** 实体。

- **仅局域网**访问网关 `http://<NAS>:8185`（不走云端）
- 打开 = 发送 WOL（网关本地魔术包，含 1 秒补发）
- 关闭 = 网关执行 `shutdown`（可在选项中改为 sleep/reboot/hibernate）
- 状态 = 主机 **可达性探测**（ping），不是真实电源状态

本插件是 **fnos_tw03 的附属**，仓库路径 `device/fnos_tw03/ha/`。
