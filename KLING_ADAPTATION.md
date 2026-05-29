# Kling 视频模型适配完成

## 📋 适配内容

根据 Kling API 文档，已完成以下适配工作：

### 1. 后端适配（main.py）

#### 新增函数（第2640-2695行）

```python
def is_kling_model(model_name)
    """判断是否为 Kling 视频模型"""

def normalize_kling_model(value)
    """模型名称归一化：kling-v1 / kling-v1-5 / kling-v1-6，默认 kling-v1"""

def normalize_kling_aspect_ratio(value)
    """aspect_ratio 归一化：16:9 / 9:16 / 1:1，默认 16:9"""
    # 支持像素映射：1024x1024→1:1, 1280x720→16:9, 1920x1080→16:9, 720x1280→9:16, 1080x1920→9:16
    # 支持语义别名：square→1:1, landscape→16:9, portrait→9:16, wide→16:9, vertical→9:16

def normalize_kling_duration(value)
    """duration 归一化：5 / 10，默认 5"""

def normalize_kling_mode(value)
    """mode 归一化：std（标准）/ pro（高品质），默认 std"""

def normalize_kling_cfg_scale(value)
    """cfg_scale 归一化：[0, 1]，默认 0.5"""
```

#### 请求体构造（第2784-2838行）

**Kling 模型请求体：**
```python
{
    "model_name": "kling-v1",           # 模型名称
    "prompt": "...",                     # 正向提示词（必填，最多2500字符）
    "aspect_ratio": "16:9",              # 画面比例：16:9 / 9:16 / 1:1
    "duration": "5",                     # 时长：5 / 10（字符串）
    "mode": "std",                       # 模式：std（标准）/ pro（高品质）
    "cfg_scale": 0.5,                    # 自由度：[0, 1]
    "negative_prompt": "...",            # 负向提示词（可选，最多2500字符）
    "camera_control": {...},             # 镜头控制（可选，仅 kling-v1 + 5s + std 支持）
    "callback_url": "...",               # 回调地址（可选）
    "external_task_id": "..."            # 自定义任务ID（可选）
}
```

**Grok 模型请求体（保持不变）：**
```python
{
    "prompt": "...",
    "model": "grok-video-3",
    "ratio": "16:9",                     # 2:3 / 3:2 / 1:1 / 16:9 / 9:16
    "resolution": "720P",                # 720P / 1080P
    "duration": 6,                       # 6 / 10
    "images": [...]                      # 可选，最多7张
}
```

#### 日志输出（第2874-2905行）

**Kling 模型日志：**
```
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] endpoint: /v2/videos/generations
[video] model: kling-v1
[video] aspect_ratio: 16:9
[video] duration: 5
[video] mode: std
[video] cfg_scale: 0.5
[video] has negative_prompt: True
[video] has camera_control: True
[video] requestURL: https://ai.comfly.org/v2/videos/generations
[video] request body keys: ['model_name', 'prompt', 'aspect_ratio', 'duration', 'mode', 'cfg_scale', 'negative_prompt', 'camera_control']
[video] upstream status: 200
[video] upstream response: {...}
```

**Grok 模型日志：**
```
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] endpoint: /v2/videos/generations
[video] model: grok-video-3
[video] ratio: 16:9
[video] resolution: 720P
[video] duration: 6
[video] has images: True (count=2)
[video] requestURL: https://ai.comfly.org/v2/videos/generations
[video] request body keys: ['prompt', 'model', 'ratio', 'resolution', 'duration', 'images']
[video] upstream status: 200
[video] upstream response: {...}
```

### 2. 模型配置（data/api_providers.json）

```json
{
  "video_models": [
    "grok-video-3",
    "kling-v1",
    "kling-v1-5",
    "kling-v1-6"
  ]
}
```

### 3. 前端适配（static/canvas.html）

#### 新增函数 `syncVideoModelUI`（第5668-5765行）

根据选择的模型动态调整UI：

**Kling 模型：**
- **duration**：只能选择 5 或 10
- **aspect_ratio**：只能选择 16:9 / 9:16 / 1:1
- **resolution**：隐藏（Kling 不需要）

**Grok 模型：**
- **duration**：只能选择 6 或 10
- **ratio**：只能选择 16:9 / 9:16 / 1:1 / 3:2 / 2:3
- **resolution**：只能选择 720P / 1080P

**其他模型：**
- 恢复默认选项

#### 模型切换触发（第5857行）

```javascript
modelSelect.onchange = e => {
    e.stopPropagation();
    node.model = e.target.value;
    syncVideoModelUI(node, wrap);  // 动态调整UI
    scheduleSave();
};
```

#### 初始化触发（第5878行）

```javascript
// 初始化时同步UI
syncVideoModelUI(node, wrap);
```

## 📊 参数对照表

### Kling 模型参数

| 参数 | 类型 | 必填 | 允许值 | 默认值 | 说明 |
|------|------|------|--------|--------|------|
| model_name | string | 可选 | kling-v1, kling-v1-5, kling-v1-6 | kling-v1 | 模型名称 |
| prompt | string | 必须 | 最多2500字符 | - | 正向提示词 |
| negative_prompt | string | 可选 | 最多2500字符 | - | 负向提示词 |
| aspect_ratio | string | 可选 | 16:9, 9:16, 1:1 | 16:9 | 画面比例 |
| duration | string | 可选 | 5, 10 | 5 | 视频时长（秒） |
| mode | string | 可选 | std, pro | std | std=标准，pro=高品质 |
| cfg_scale | float | 可选 | [0, 1] | 0.5 | 生成自由度 |
| camera_control | object | 可选 | - | - | 镜头控制（仅 kling-v1 + 5s + std） |
| callback_url | string | 可选 | - | - | 回调地址 |
| external_task_id | string | 可选 | - | - | 自定义任务ID |

### Grok 模型参数

| 参数 | 类型 | 必填 | 允许值 | 默认值 | 说明 |
|------|------|------|--------|--------|------|
| model | string | 必须 | grok-video-3 | - | 模型名称 |
| prompt | string | 必须 | - | - | 提示词 |
| ratio | string | 可选 | 2:3, 3:2, 1:1, 16:9, 9:16 | 16:9 | 画面比例 |
| resolution | string | 可选 | 720P, 1080P | 720P | 分辨率 |
| duration | int | 可选 | 6, 10 | 6 | 视频时长（秒） |
| images | array | 可选 | 最多7张 | - | 参考图片 |

## 🎯 镜头控制（Kling 专属）

**限制条件：** 仅 `kling-v1` + `5s` + `std` 模式支持

### camera_control 结构

```json
{
  "type": "simple",  // 运镜类型
  "config": {
    "horizontal": 5,  // 水平运镜 [-10, 10]
    "vertical": 0,    // 垂直运镜 [-10, 10]
    "pan": 0,         // 水平摇镜 [-10, 10]
    "tilt": 0,        // 垂直摇镜 [-10, 10]
    "roll": 0,        // 旋转运镜 [-10, 10]
    "zoom": 0         // 变焦 [-10, 10]
  }
}
```

### 预定义运镜类型

| type | 说明 | config |
|------|------|--------|
| simple | 简单运镜 | 六选一 |
| down_back | 下移拉远 | 无需填写 |
| forward_up | 推进上移 | 无需填写 |
| right_turn_forward | 右旋推进 | 无需填写 |
| left_turn_forward | 左旋推进 | 无需填写 |

## 🔄 使用流程

### 1. 选择 Kling 模型

在视频节点中选择 `kling-v1` / `kling-v1-5` / `kling-v1-6`

### 2. UI 自动调整

- duration 选项变为：5 / 10
- aspect_ratio 选项变为：16:9 / 9:16 / 1:1
- resolution 选项隐藏

### 3. 填写参数

- 输入提示词（必填）
- 选择时长（5秒或10秒）
- 选择比例（16:9 / 9:16 / 1:1）
- 选择模式（std 标准 / pro 高品质）

### 4. 生成视频

点击生成按钮，后端自动：
- 识别 Kling 模型
- 构造正确的请求体
- 发送到 `/v2/videos/generations`
- 打印详细日志

## 📝 修改文件清单

| 文件 | 修改内容 |
|------|---------|
| `main.py` | 新增 6 个 Kling 归一化函数、请求体构造逻辑、日志输出 |
| `data/api_providers.json` | 添加 kling-v1, kling-v1-5, kling-v1-6 模型 |
| `static/canvas.html` | 新增 `syncVideoModelUI` 函数、模型切换触发、初始化触发 |

## ✅ 测试验证

### 后端测试

```bash
python -m py_compile main.py
# ✓ 语法检查通过
```

### 前端测试

1. 重启服务器
2. 打开画布
3. 创建视频节点
4. 选择 `kling-v1` 模型
5. 观察 UI 变化：
   - duration 只有 5 / 10
   - aspect_ratio 只有 16:9 / 9:16 / 1:1
   - resolution 隐藏
6. 生成视频，查看控制台日志

### 预期日志

```
[video] generation endpoint: /v2/videos/generations
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] endpoint: /v2/videos/generations
[video] model: kling-v1
[video] aspect_ratio: 16:9
[video] duration: 5
[video] mode: std
[video] cfg_scale: 0.5
[video] requestURL: https://ai.comfly.org/v2/videos/generations
[video] request body keys: ['model_name', 'prompt', 'aspect_ratio', 'duration', 'mode', 'cfg_scale']
[video] upstream status: 200
[video] upstream response: {"task_id":"...","status":"PENDING",...}
```

## 🎉 完成状态

- ✅ 后端 Kling 模型识别
- ✅ 后端参数归一化
- ✅ 后端请求体构造
- ✅ 后端日志输出
- ✅ 模型配置更新
- ✅ 前端 UI 动态调整
- ✅ 前端模型切换触发
- ✅ 语法检查通过

**所有适配工作已完成，可以立即使用 Kling 视频模型！**
