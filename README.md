# GCP 3X-UI Kit

一个 Python 脚本，在 Google Cloud VPS 上安装 3X-UI 并导出 FlClash 配置，无需手动拼接 YAML。

[English](README.en.md) | [FlClash 模板说明](docs/FLCLASH.md)

**环境：** Google Compute Engine、Ubuntu x86_64、公网 IPv4、sudo 权限。已在三台 Google Cloud VPS 上实测；其他云厂商暂未支持。

## 快速入门

### 1. 上传脚本

下载 [gcp-3xui.py](gcp-3xui.py)，在 Google Cloud 控制台打开 VPS 的 SSH 窗口，使用上传文件功能将脚本上传到用户主目录。

### 2. 执行安装

从普通 SSH 用户执行：

```bash
cd ~
sudo apt-get update
sudo apt-get install -y python3 curl ca-certificates
sudo python3 -I gcp-3xui.py
```

### 3. 下载配置

安装完成后，终端会打印生成的 YAML 文件路径。默认文件位于：

```
~/FlClash-GCP-New.yaml
```

如果文件已存在，脚本会自动使用带随机后缀的新文件名。也可以用以下命令查看：

```bash
ls -lh ~/FlClash-GCP-New*.yaml
```

在 SSH 窗口点击「下载文件」，填入脚本输出的完整路径。将下载的 YAML 导入 FlClash 即可。

## FlClash 模板

模板包含 DNS、TUN 和完整分流配置，而不只是一个代理节点：

- 14 个策略组，涵盖媒体、AI、游戏和网络测试等类别。
- 28 个规则集、28 条分流规则。
- Fake-IP DNS、TUN 与流量嗅探。
- 用户节点信息在安装时生成，无须手工替换配置。

## 注意事项

脚本会下载官方 3X-UI 安装程序并以管理员权限执行。请先审阅源码，在自有 VPS 上使用，并备份已有环境。管理面板默认仅在本机监听。

生成的 YAML、面板密码和状态文件包含私密信息，不要上传到 GitHub。当前为初始预览版，完整回归测试尚未完成。

## 相关项目

[3X-UI](https://github.com/MHSanaei/3x-ui) · [FlClash](https://github.com/concord-net/FlClash) · [规则集](https://github.com/DustinWin/ruleset_geodata)

本项目采用 [GPL-3.0](LICENSE) 许可；第三方资源保留其各自许可证。详见 [THIRD_PARTY.md](THIRD_PARTY.md)。
