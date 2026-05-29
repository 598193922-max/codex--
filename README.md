# 中舟

> 中舟 —— 基于 ComfyUI 与多家在线 AI 平台的本地无限画布工作台。

## 项目简介

中舟是一款桌面端的 AI 创作工作台。它以「无限画布」为核心，把 ComfyUI 本地后端与第三方 AI Provider（ModelScope、Comfly 等）的能力，整合到一个统一的可视化画布中，方便快速搭建、组合、迭代生成式工作流。

## 主要特性

- 🎨 **无限画布**：在自由画布上组织生成节点、参考图、引用关系，所见即所得。
- 🔌 **ComfyUI 接入**：支持多 ComfyUI 实例、可视化加载/配置工作流。
- 🌐 **多 Provider**：内置 ModelScope，支持自定义 OpenAI 兼容 / apimart 协议平台。
- 💾 **零依赖持久化**：所有数据落在本地 JSON 文件，便于备份与迁移。
- 🌗 **明暗主题 & 中英文**：自带主题切换与 i18n。

## 系统要求

- Windows 10/11 或 macOS 10.14+
- Python 3.10+（Windows 版自带便携式 Python，无需手动安装）
- 可选：本地运行的 ComfyUI（默认 `127.0.0.1:8188`）

## 快速开始

### Windows

直接双击 `启动服务.bat` 即可。脚本会：

1. 调用项目内置的 `python/python.exe` 运行 `main.py`；
2. 自动检测局域网 IP，并在 3 秒后用默认浏览器打开 `http://<局域网IP>:3000/`。

### macOS

首次使用：

1. 右键点击 `mac-修复权限.command` → "打开"，移除 Gatekeeper 隔离属性。
2. 双击 `mac-启动服务.command` 启动服务。

详见 [`MAC-使用说明.md`](./MAC-使用说明.md)。

### 访问

- 本机：`http://127.0.0.1:3000/`
- 局域网：`http://<本机IP>:3000/`

## 配置

- API Key 与平台地址可在 Web 端「API 设置」中维护；保存后写入 `API/.env`。
- ComfyUI 多实例与工作流可在「ComfyUI 设置」中维护，本地存放于 `workflows/`。
- 画布数据位于 `data/canvases/`，对话与历史分别位于 `data/conversations/` 与 `history.json`。

## 目录结构（运行后）

```
中舟/
├── main.py              # 后端服务（FastAPI）
├── 启动服务.bat         # Windows 启动器
├── mac-启动服务.command # macOS 启动器
├── static/              # 前端
├── workflows/           # ComfyUI API-格式工作流
├── python/              # Windows 便携式 Python
├── data/                # 运行期数据（画布、对话、Provider 配置）
├── assets/              # 上传/输出图像
└── docs/                # 项目文档
```

## 文档

- [`docs/project-analysis.md`](./docs/project-analysis.md) — 项目结构与 API 全量分析

## 许可证

本项目衍生自上游开源项目，**保留原始开源协议与版权声明**。如上游项目附带 LICENSE / 版权头，请在分发与二次开发时一并保留。
