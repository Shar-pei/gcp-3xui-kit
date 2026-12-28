# FlClash 模板

内置模板包含一个节点、14 个策略组、28 个规则集和 28 条分流规则。

## 分流

策略组覆盖通用节点选择、AI 平台、视频媒体、游戏、网络测试及国内域名/IP 等类别。规则数据来自 [ruleset_geodata](https://github.com/DustinWin/ruleset_geodata)。

## 网络配置

- Fake-IP DNS
- TUN
- 流量嗅探
- IPv6 设置

节点地址、UUID、公钥和 Short ID 在脚本运行时填入。仓库中的模板只保留占位符，没有维护者的真实节点信息。实际生成的 YAML 包含连接凭据，请妥善保管。

不同版本客户端的兼容性以实际测试为准。
