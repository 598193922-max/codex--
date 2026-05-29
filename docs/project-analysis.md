# 项目分析报告：ComfyUI-API-Modelscope

> 本文档对当前工作目录 `D:\AI\zhongzhou1.2` 下的开源项目进行全面只读分析，覆盖技术栈、目录结构、入口、核心模块、数据持久化、API、配置文件与部署方式。文档基于源码静态阅读得出，所有结论可在引用的 `file:line` 中复核。

---

## 1. 项目概览

| 项 | 内容 |
|---|---|
| 当前内部代号 | `ComfyUI-API-Modelscope`（启动脚本/说明文档中出现） |
| 浏览器标题 | `AI Studio`（`static/index.html:8`） |
| 类型 | 基于 FastAPI 的本地 Web 应用，作为 **ComfyUI 后端 + 第三方 LLM/图像 API（Comfly、ModelScope 等）** 的统一前端代理 |
| 形态 | 单体 Python 服务 + 多页 iframe 前端；自带可移植 Python 运行时（Windows） |
| 主端口 | `3000`（`main.py:3765`） |
| 默认 ComfyUI 后端 | `127.0.0.1:8188`（`main.py:219`） |

---

## 2. 技术栈

### 后端
- **运行时**：Python 3.10（项目根目录附带 `python/` 便携式分发与 `python.zip`）
- **Web 框架**：`FastAPI` + `uvicorn`（`main.py:21`、`main.py:3763-3765`）
- **HTTP 客户端**：`httpx`（异步）+ `requests`（同步，主要面向 ComfyUI 本地后端）+ `urllib`
- **WebSocket**：FastAPI 原生 `WebSocket`，用于在线人数 / 队列状态 / 新图片广播（`main.py:65-157`）
- **图像处理**：`Pillow (PIL)`
- **数据模型**：`pydantic` `BaseModel`
- **配置加载**：自实现的 `.env` 解析器（`main.py:201-217`），从 `API/.env` 读取 key/base_url 等

### 前端
- 纯静态 HTML/CSS/JS（多页 iframe 组合），无构建工具
- `Tailwind CSS`（CDN：`cdn.tailwindcss.com`，`static/index.html:26`）
- `Google Fonts` Space Grotesk
- 自实现的主题（`static/theme.js`、`static/theme.css`）与国际化（`static/i18n.js`，含中英文）
- 入口为 `static/index.html`，通过侧边栏切换 iframe，每个功能页是独立 HTML

### 第三方服务集成
- **ComfyUI**：本地多实例（`COMFYUI_INSTANCES` 环境变量，逗号分隔，`main.py:219`）
- **Comfly**（`https://ai.comfly.chat`）：聚合 LLM / 图像 / 视频 API
- **ModelScope**：`https://api-inference.modelscope.cn/v1`，OpenAI 协议（`main.py:225`）
- 支持自定义 `provider`（`openai` 或 `apimart` 协议），可在 `api_providers.json` 中扩展

---

## 3. 目录结构

```
zhongzhou1.2/
├── main.py                        # 全部后端服务（约 3765 行单文件）
├── 启动服务.bat                   # Windows 启动脚本（嵌入式 Python + 自动打开浏览器）
├── mac-启动服务.command           # macOS 启动器（含 quarantine 清理 + 调用 启动服务.py）
├── mac-修复权限.command           # macOS Gatekeeper 修复脚本
├── MAC-使用说明.md                # macOS 使用文档
├── python/                        # 便携式 Python 3.10 运行时（Windows 用）
├── python.zip                     # 便携 Python 的压缩备份
├── workflows/                     # 内置 ComfyUI API-格式工作流
│   ├── Z-Image.json               # 文生图（默认 WORKFLOW_PATH，main.py:164）
│   ├── Z-Image-Enhance.json       # 细节增强
│   ├── Flux2-Klein.json           # 图片编辑
│   ├── upscale.json               # 放大
│   └── 2511.json
└── static/                        # 前端
    ├── index.html                 # 应用外壳（侧栏 + iframe 容器）
    ├── zimage.html                # 文生图
    ├── enhance.html               # 细节增强
    ├── klein.html                 # 图片编辑（Flux2-Klein）
    ├── angle.html                 # 角度控制
    ├── online.html                # 在线生图
    ├── gpt-chat.html              # GPT 对话
    ├── canvas.html                # 无限画布（核心功能）
    ├── api-settings.html          # API 设置
    ├── comfyui-settings.html      # ComfyUI 工作流设置
    ├── login.html
    ├── i18n.js                    # 中英文翻译
    ├── theme.js / theme.css       # 主题/暗黑模式
    ├── history-bulk-manager.js
    ├── image-preview.js
    └── logo.png
```

运行期会自动创建的目录/文件（非源码携带）：

| 路径 | 说明 |
|---|---|
| `API/.env` | API Key 与 Base URL 等配置（`main.py:171`） |
| `data/conversations/` | GPT 对话历史（按用户 ID 分子目录，`main.py:173`） |
| `data/canvases/` | 无限画布数据（每画布一个 `.json`，`main.py:174`） |
| `data/api_providers.json` | 自定义 API Provider 列表（`main.py:175`） |
| `global_config.json` | 全局配置（`main.py:176`，含部分兼容旧版的字段） |
| `history.json` | ComfyUI 生成历史记录（最多 5000 条，`main.py:170`、`main.py:896-897`） |
| `assets/input/`、`assets/output/` | 上传的参考图 & 本地落盘的输出（`main.py:168-169`） |
| `output/` | 生成输出目录（`main.py:166`） |

---

## 4. 启动入口

### 应用启动入口
- **唯一入口**：`main.py`
- **入口段**（`main.py:3763-3765`）：
  ```python
  if __name__ == "__main__":
      import uvicorn
      uvicorn.run(app, host="0.0.0.0", port=3000)
  ```
- **首次启动**会执行 `ensure_runtime_config_files()`（`main.py:190`）和 `load_env_file()`（`main.py:201`），并在 `startup` 事件中绑定全局事件循环（`main.py:140-143`）。

### 用户启动方式
- **Windows**：双击 `启动服务.bat`，脚本通过本地 `python/python.exe` 执行 `main.py`，并在 3 秒后用 `start` 命令自动打开 `http://<LAN_IP>:3000/`。
- **macOS**：双击 `mac-启动服务.command`，调用 `python3 启动服务.py`（仓库中没有该文件，可能需要用户自行准备或随发行包提供）。

### 浏览器入口
- 根路由 `GET /` 直接返回 `static/index.html`（`main.py:1846-1848`）。

---

## 5. 核心模块（按功能划分）

整个后端是一个单文件 `main.py`，但内部按职责可逻辑划分如下：

| 模块 | 行号范围 | 职责 |
|---|---|---|
| **WebSocket 状态管理** | `main.py:64-157` | `ConnectionManager` 维护在线连接、向所有客户端广播在线人数 / 新图 / 画布更新 |
| **配置与 Provider 管理** | `main.py:159-630` | env 加载、API Provider 增删改、Modelscope/Comfly 默认 LoRA & 模型列表、Key 写入 `API/.env` |
| **历史记录 & 输出目录** | `main.py:880-1020` | `history.json` 读写；输出图片 URL/路径互转 |
| **会话（GPT 对话）持久化** | `main.py:916-960` | `data/conversations/<user_id>/` 每会话一个 JSON |
| **画布（核心）** | `main.py:980-1060` | `data/canvases/*.json` 读写、回收站、批量元信息扫描 |
| **ComfyUI 接入** | `main.py:1600-1900` 等 | `/api/upload`、`/api/view`、`/generate`、`/api/generate`，多后端轮询 |
| **AI Provider 接入** | `main.py:2200-2600` 等 | `/api/online-image`、`/api/canvas-image-tasks`、`/api/canvas-video`、`/api/canvas-llm`、`/api/chat`、`/api/chat/stream` |
| **画布数据 API** | `main.py:2624-2740` | 增/删/恢复/彻底删除 + 资源缓存 |
| **角度控制** | `main.py:2991-3160` | `/api/angle/generate`、`/api/angle/poll_status` |
| **工作流管理** | `main.py:3583-3761` | `/api/workflows`：列表、读取、上传、删除、修改 config、运行测试；ComfyUI 实例 CRUD |
| **入口异常处理** | `main.py:308-313` | 把 pydantic 校验错误翻译为中文友好提示 |

---

## 6. 数据库相关代码

**本项目没有传统数据库**（没有 SQLite/MySQL/Postgres 的连接代码），所有持久化通过 **文件 JSON** 实现，并发安全通过 `threading.Lock` 控制。锁清单（`main.py:179-185`）：

- `QUEUE_LOCK` — ComfyUI 队列状态
- `HISTORY_LOCK` — `history.json`
- `GLOBAL_CONFIG_LOCK` — `global_config.json`、`api_providers.json`、`API/.env`
- `CONVERSATION_LOCK` — `data/conversations/`
- `CANVAS_LOCK` — `data/canvases/`
- `LOAD_LOCK` — 启动期加载

注：`python/_sqlite3.pyd` 只是便携 Python 的标准库扩展，**项目代码本身未使用 SQLite**。

主要持久化点（按文件）：

| 文件/目录 | 读写代码位置 |
|---|---|
| `API/.env` | `main.py:201-217`（读）、`main.py:597-620`（写） |
| `data/api_providers.json` | `main.py:529-546` |
| `data/conversations/<uid>/<cid>.json` | `main.py:916-960` |
| `data/canvases/<id>.json` | `main.py:980-1060`，含回收站（trash）字段 |
| `history.json` | `main.py:880-900` |
| `global_config.json` | 由 `GLOBAL_CONFIG_LOCK` 保护，存放部分历史字段 |

---

## 7. API 接口位置

所有 API 都定义在 `main.py` 中，路由集中分布。完整清单（`main.py` 行号）：

### 基础
- `GET /` — 返回 `index.html`（`1846`）
- `WebSocket /ws/stats` — 在线人数 + 队列广播（`145`）

### ComfyUI / 资源
- `GET /api/view` — 透传 ComfyUI 图像，并兜底本地 `assets/`（`1850`）
- `GET /api/download-output` — 下载本地输出（`1873`）
- `POST /api/upload` — 上传到 ComfyUI input（`1881`）
- `POST /api/ai/upload` — 上传 AI 参考图到 `assets/input/`（`1909`）

### 配置 / Provider
- `GET /api/config` — 前端启动配置（`1927`）
- `GET /api/models` — 当前模型列表（`1945`）
- `GET /api/providers` / `PUT /api/providers` — Provider 配置（`1949`、`1953`）
- `GET /api/config/token` — Token 状态（`1992`）
- `POST /api/providers/test-connection` — 连通性测试（`2013`）
- `POST /api/providers/probe-async` — 异步探测（`2061`）
- `POST /api/providers/fetch-models` + `GET /api/providers/{provider_id}/fetch-models` — 拉取模型列表（`2159`、`2167`）

### AI 业务
- `POST /api/online-image` — 在线生图（`2223`）
- `POST /api/canvas-image-tasks` + `GET /api/canvas-image-tasks/{task_id}` — 画布图像任务（`2252`、`2268`）
- `POST /api/canvas-video` — 画布视频生成（`2357`）
- `POST /api/canvas-llm` — 画布 LLM 节点（`2533`）
- `POST /api/chat` + `POST /api/chat/stream` — GPT 对话（`2741`、`2828`）

### 会话 & 画布
- `GET/POST /api/conversations`、`GET/DELETE /api/conversations/{id}`（`2599-2624`）
- `GET /api/canvases`、`GET /api/canvases/trash`、`POST /api/canvases`（`2624-2632`）
- `GET /api/canvases/{id}/meta`、`GET /api/canvases/{id}`（`2636`、`2646`）
- `POST /api/canvas-assets/check`、`POST /api/canvas-assets/download`（`2650`、`2663`）
- `PUT /api/canvases/{id}`、`DELETE /api/canvases/{id}`、`POST /api/canvases/{id}/restore`、`DELETE /api/canvases/{id}/purge`（`2696-2740`）

### 历史
- `GET /api/history`、`POST /api/history/delete`（`2917`、`2948`）
- `GET /api/queue_status`（`2940`）

### 生成（ComfyUI 工作流）
- `POST /api/angle/generate` + `POST /api/angle/poll_status`（`2991`、`3064`）
- `POST /generate` — 旧版接口（`3162`）
- `POST /api/ms/generate` — ModelScope（`3255`）
- `POST /api/generate` — 通用 ComfyUI 提交（`3361`）

### ComfyUI 实例 & 工作流管理
- `GET/PUT /api/comfyui/instances`（`3583`、`3587`）
- `GET /api/workflows`、`GET /api/workflows/{name}`、`POST /api/workflows`、`PUT /api/workflows/{name}/config`、`DELETE /api/workflows/{name}`、`POST /api/workflows/{name}/run`（`3623-3721`）

---

## 8. 配置文件

| 文件 | 角色 | 来源 |
|---|---|---|
| `API/.env` | API Key、Base URL、模型列表覆盖（如 `COMFYUI_INSTANCES`、`COMFLY_API_KEY`、`MODELSCOPE_API_KEY`、`COMFLY_BASE_URL`、`CHAT_MODEL`、`IMAGE_MODEL`、`MODELSCOPE_CHAT_MODELS` 等） | 运行时自动创建，由 `/api/providers` PUT 修改 |
| `data/api_providers.json` | 自定义 Provider 详细配置（含 ms_loras、模型列表、协议、端点覆盖） | API 写入 |
| `global_config.json` | 全局配置（兼容旧版字段） | API 写入 |
| `workflows/*.json` | ComfyUI API-格式工作流模板 | 仓库内置 + 用户上传 |
| `workflows/*.config.json` | 工作流暴露给画布的字段配置（如何渲染表单） | 由 `PUT /api/workflows/{name}/config` 写入 |
| `history.json` | 生成历史（截断 5000 条） | 自动维护 |

环境变量（部分关键项，均可通过 `API/.env` 提供）：

| 变量 | 默认 | 说明 |
|---|---|---|
| `COMFYUI_INSTANCES` | `127.0.0.1:8188` | 逗号分隔的 ComfyUI 后端列表 |
| `COMFLY_BASE_URL` | `https://ai.comfly.chat` | Comfly API 基址 |
| `COMFLY_API_KEY` | 空 | Comfly Key |
| `MODELSCOPE_API_KEY` | 空 | ModelScope Key |
| `CHAT_MODEL` | `gpt-4o-mini` | 默认 LLM |
| `IMAGE_MODEL` | `gpt-image-2` | 默认图像模型 |
| `IMAGE_POLL_INTERVAL` | `2` 秒 | 图像任务轮询间隔 |
| `IMAGE_TASK_TIMEOUT` | `120` 秒 | 图像任务超时 |
| `VIDEO_POLL_TIMEOUT` | `1800` 秒 | 视频任务超时 |

---

## 9. 部署方式

项目以 **桌面单机便携应用** 的方式分发，没有 Docker / 容器配置，也没有 PaaS / CI 配置。

### Windows
1. 下载/解压完整目录（包含便携式 `python/`）。
2. 双击 `启动服务.bat`：
   - 自动选用 `python/python.exe`，若不存在则回退系统 `python`。
   - 通过 PowerShell 获取局域网 IPv4，构造 `APP_URL`。
   - 3 秒后用 `start %APP_URL%` 自动开浏览器。
   - 前台执行 `python main.py`，端口 `3000`，监听 `0.0.0.0`。

### macOS
1. 首次右键 → "打开" `mac-修复权限.command` 移除 Gatekeeper 隔离属性，并对相关脚本 `chmod +x`。
2. 之后双击 `mac-启动服务.command`，它会调用 `python3 启动服务.py`（启动器，包含自动依赖安装）。
3. 依赖：`fastapi uvicorn httpx pillow requests pydantic python-dotenv websockets watchfiles`（参见 `MAC-使用说明.md`）。

### 网络与访问
- 监听 `0.0.0.0:3000`，**默认 CORS 全开放**（`main.py:57-62`），允许任意 origin/方法/头部。
- 本机访问：`http://127.0.0.1:3000/`，局域网访问由启动脚本展示。

### 注意事项 / 风险点
- **CORS 全通配 + 无认证**：仅适合本机/可信网络使用，不要直接暴露到公网。
- 多个目录（`API/`、`data/`、`assets/`、`output/`）在首次运行时自动创建并写入；分发包不应预置敏感 Key。
- ComfyUI 后端不可用时部分接口会逐个尝试 `COMFYUI_INSTANCES` 列表，失败兜底本地 `assets/`。

---

## 10. 结论

- 这是一个 **本地优先、单文件后端 + 多 iframe 前端** 的 AI 创作工作台，主打用 ComfyUI + 在线 AI Provider 联合驱动 "无限画布" 工作流。
- **零数据库依赖**，所有持久化均为 JSON 文件，便于打包分发。
- **可扩展点**：`data/api_providers.json` 中新增 Provider；`workflows/` 中放入 API-格式 ComfyUI 工作流后由前端可视化配置。
- **下一步常见改造**：
  1. 增加鉴权（当前 0 认证）
  2. 拆分 `main.py`（3700+ 行单文件，模块化收益明显）
  3. 引入构建管线（当前前端全部静态 + CDN Tailwind，可以脱离 CDN）
  4. Docker 化（运行依赖明确，单端口，适合容器化）
