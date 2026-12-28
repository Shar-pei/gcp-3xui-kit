# GCP 3X-UI Kit | VPS 一键部署与 FlClash 配置导出

**面向 Google Cloud VPS / Ubuntu 的 3X-UI 配置管理工具。** 将原本需要分开完成的服务器安装、面板配置与客户端文件整理合并为一个 Python 脚本，同时附带结构化的 FlClash 模板。

[English](README.en.md) · [配置模板](docs/FLCLASH.md) · [使用说明](docs/USAGE.md) · [安全](SECURITY.md) · [贡献](CONTRIBUTING.md)

> 当前为 v0.1.0 初始预览版。维护者已在三台 Google Cloud VPS 上完成实机测试；另已完成 Python 语法、模板 YAML 结构及敏感字段检查。其他云厂商及完整独立回归测试尚未验证。不是 3X-UI、FlClash 或 Google 的官方项目。


## 🚀 快速入门

> 适用环境：你有权管理的 Google Cloud Ubuntu amd64 VPS，具备公网 IPv4 和 sudo 权限。推荐使用全新的、已备份的实例。脚本会以管理员权限修改系统；运行前请先审阅源码与[安全说明](SECURITY.md)。

### 1. 下载并上传脚本

打开 [gcp-3xui.py](gcp-3xui.py)，下载源码文件，保持文件名为 `gcp-3xui.py`。

在 Google Cloud 控制台打开实例的 SSH 窗口，使用右上角的上传文件按钮，将脚本上传到普通 SSH 用户的主目录。

### 2. 在 VPS 上运行

在普通 SSH 用户（不要先切换为 root）下复制执行以下命令：

```bash
cd ~
sudo apt-get update
sudo apt-get install -y python3 curl ca-certificates
sudo python3 -I gcp-3xui.py
```

脚本结束时会输出生成配置文件的完整路径。首次执行会修改系统，请勿在未经备份的关键实例直接运行。

### 3. 获取 FlClash 配置文件

默认生成 `~/FlClash-GCP-New.yaml`；如果文件已存在，将生成带随机后缀的另一个文件。

查看生成文件：

```bash
ls -lh ~/FlClash-GCP-New*.yaml
```

在 Google Cloud SSH 窗口中选择下载文件，输入脚本运行结束时显示的完整路径。保存到自己的设备后，在 FlClash 中选择从本地文件导入，并检查客户端是否能正常识别配置。

**注意：** 生成后的 YAML 包含真实节点信息，仅保存在自己的设备，不要上传 GitHub 或分享日志。


## 它解决什么问题？

手动维护自己的 VPS 时，通常需要分别处理服务安装、面板配置，以及客户端配置文件的一致性。本项目提供单文件入口，保留源模板的实际配置结构，避免在多个文件之间手动搬运数据。

| 特点 | 当前实现 |
|---|---|
| 部署入口 | 单个 Python 3 脚本 |
| 服务平台 | Google Compute Engine，Ubuntu amd64（维护者已实测三台 GCE VPS） |
| 管理面板 | 3X-UI，默认限制为本机访问 |
| 客户端文件 | 生成 FlClash YAML 配置（其他客户端版本兼容性待验证） |
| 模板内容 | 14 个策略组、28 个规则集、28 条规则 |
| DNS 与网络 | Fake-IP DNS、TUN、IPv6 设置和嗅探配置 |
| 私人信息 | 节点信息在运行时生成；仓库只保存占位符 |

## 项目文件

```
gcp-3xui-kit/
├── gcp-3xui.py
├── README.md
├── README.en.md
├── docs/
│   ├── FLCLASH.md
│   ├── USAGE.md
│   ├── SPEC.md
│   ├── REVIEW.md
│   └── RELEASE-CHECKLIST.md
├── CONTRIBUTING.md
├── SECURITY.md
├── THIRD_PARTY.md
└── CHANGELOG.md
```

## 使用前

需要一台自己拥有或有明确管理权限的 GCE VPS，Ubuntu amd64、公网 IPv4、具备必要的系统管理权限。当前脚本会修改服务与系统状态，首次使用请先备份并在隔离的测试环境验证。详见 [使用与安全边界](docs/USAGE.md)，其中给出原有单脚本入口和生成文件说明。

## FlClash 模板

模板不是简单的单节点列表，而是具有独立策略组、DNS、规则集及客户端网络设置的完整配置结构。所有用于识别实际节点的关键字段均以占位符保存在脚本中。真实生成的文件属于私人配置，不应提交到 GitHub。

模板来源和第三方数据的说明见 [第三方来源](THIRD_PARTY.md)。规则数据由外部项目维护，不由本仓库原创或随仓库打包。

## 常见问题

**可以用于其他云厂商吗？** 暂未确认。脚本依赖 GCE 的实例元数据，当前不宣称兼容其他 VPS 平台。

**需要单独购买域名吗？** 当前原始脚本的环境依赖见使用说明；请依据自己拥有的合法网络环境评估，不建议直接在生产系统运行未经验证的脚本。

**仓库里有维护者的服务器地址或密钥吗？** 已检查当前源模板的节点字段，均为占位符。运行得到的配置、状态和日志不是公开资料。

## 安全和支持

请仅在已获授权的服务器、客户端和网络中使用。遇到问题时先记录系统版本、脚本版本及脱敏后的错误信息。问题反馈可以通过 GitHub Issues 提交，不要提交实际节点信息、密码或服务日志原件。

## 许可证与致谢

本项目自行编写的代码与文档采用仓库内的 GPL-3.0 许可证；第三方组件和规则数据保留各自许可证与署名。本仓库不重新授权外部数据。
