# 使用说明

部署步骤见 [README 快速入门](../README.md#快速入门)。

## 适用环境

- Google Compute Engine，Ubuntu x86_64；
- 公网 IPv4；
- 普通 SSH 用户拥有 sudo 权限。

脚本通过 GCE 元数据读取公网 IP，因此目前不支持其他云厂商。

## 输出文件

| 文件 | 用途 |
|---|---|
| `~/FlClash-GCP-New.yaml` | FlClash 客户端配置 |
| `/root/gcp-3xui/panel.txt` | 面板登录信息 |
| `/root/gcp-3xui/state.json` | 安装状态与凭据 |
| `/root/gcp-3xui/install.log` | 安装日志 |

若客户端配置同名，脚本会追加随机后缀。以终端打印的完整路径为准。

以上文件均可能包含敏感信息，请勿公开分享。遇到问题时，在 Issue 中注明系统版本和脱敏后的错误提示。

维护者已实测三台 Google Cloud VPS，其他云厂商及完整回归测试尚待验证。
