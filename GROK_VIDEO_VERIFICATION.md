# Grok 视频接口规范验证

## 📋 API 文档要求 vs 当前实现

### ✅ 端点路径

| 项目 | 文档要求 | 当前实现 | 状态 |
|------|---------|---------|------|
| 创建视频 | `POST /v2/videos/generations` | `/v2/videos/generations` | ✅ 符合 |
| 任务查询 | `GET /v2/videos/generations/{task_id}` | `/v2/videos/generations/{task_id}` | ✅ 符合 |

### ✅ 请求头

| 字段 | 文档要求 | 当前实现 | 状态 |
|------|---------|---------|------|
| Content-Type | `application/json` | `application/json` | ✅ 符合 |
| Authorization | `Bearer {{YOUR_API_KEY}}` | `Bearer {api_key}` | ✅ 符合 |

### ✅ 请求体参数

#### 必填参数

| 参数 | 类型 | 文档要求 | 当前实现 | 状态 |
|------|------|---------|---------|------|
| prompt | string | 必填 | ✅ 必填 | ✅ 符合 |
| model | string | 必填，值为 `grok-video-3` | ✅ 必填，默认 `grok-video-3` | ✅ 符合 |

#### 可选参数

| 参数 | 类型 | 文档允许值 | 当前实现 | 状态 |
|------|------|-----------|---------|------|
| ratio | string | `2:3`, `3:2`, `1:1`, `16:9`, `9:16` | ✅ 完全一致 | ✅ 符合 |
| resolution | string | `720P`, `1080P` | ✅ 完全一致 | ✅ 符合 |
| duration | integer | `6`, `10` | ✅ 完全一致 | ✅ 符合 |
| images | array[string] | 最多 7 张参考图 | ✅ 最多 7 张 | ✅ 符合 |

### ✅ 参数归一化逻辑

#### ratio 归一化（normalize_grok_video_ratio）

**文档要求：** 只允许 `2:3`, `3:2`, `1:1`, `16:9`, `9:16`

**当前实现：**
```python
def normalize_grok_video_ratio(value):
    # 直接命中
    allowed = {"2:3", "3:2", "1:1", "16:9", "9:16"}
    if raw in allowed:
        return raw
    
    # 像素映射
    pixel_map = {
        "1024x1024": "1:1",
        "1280x720": "16:9",
        "1920x1080": "16:9",
        "720x1280": "9:16",
        "1080x1920": "9:16",
        "1152x768": "3:2",
        "768x1152": "2:3",
    }
    
    # 语义别名
    alias_map = {
        "square": "1:1",
        "landscape": "16:9",
        "portrait": "9:16",
        "wide": "16:9",
        "vertical": "9:16",
        "4:3": "3:2",
        "3:4": "2:3",
    }
    
    # 默认 16:9
    return "16:9"
```

**状态：** ✅ 符合（增强版，向下兼容）

#### resolution 归一化（normalize_grok_video_resolution）

**文档要求：** 只允许 `720P`, `1080P`（大写 P）

**当前实现：**
```python
def normalize_grok_video_resolution(value):
    raw = str(value or "").strip()
    upper = raw.upper()
    if upper in {"720P", "1080P"}:
        return upper
    return "720P"
```

**状态：** ✅ 符合（自动转大写，容错性强）

#### duration 归一化（normalize_grok_video_duration）

**文档要求：** 只允许 `6`, `10`（整数）

**当前实现：**
```python
def normalize_grok_video_duration(value):
    try:
        n = int(value)
    except (TypeError, ValueError):
        return 6
    return n if n in {6, 10} else 6
```

**状态：** ✅ 符合

### ✅ 多图参考支持

**文档要求：**
- 最多支持 7 张参考图
- 需要在 prompt 中使用 `@img1` `@img2` ... `@img7` 引用
- 例如：`@img1 一只猫拿着刀追 @img2`

**当前实现：**
```python
# images 字段：数组，最多 7 张
grok_images = []
if image_payload:
    grok_images = [u for u in image_payload if u][:7]
elif image_with_roles:
    grok_images = [item.get("url") for item in image_with_roles if item.get("url")][:7]
if grok_images:
    body["images"] = grok_images
```

**状态：** ✅ 符合
- ✅ 最多 7 张
- ✅ 数组格式
- ✅ prompt 中的 `@img1` 等标记由前端或用户自行添加，后端透传

### ✅ 响应格式

**文档要求：**
```json
{
  "task_id": "grok:fa59842d-0252-455d-93ee-8f4b72bec9b1"
}
```

**当前实现：**
```python
raw = response.json()
task_id = raw.get("task_id") or raw.get("id")
```

**状态：** ✅ 符合（兼容多种响应格式）

### ✅ 前端 UI 适配

**文档要求的参数选项：**

| 参数 | 允许值 |
|------|--------|
| ratio | 2:3, 3:2, 1:1, 16:9, 9:16 |
| resolution | 720P, 1080P |
| duration | 6, 10 |

**当前实现（syncVideoModelUI）：**

```javascript
if (isGrok) {
    // duration: 6 或 10
    durationInput.min = 6;
    durationInput.max = 10;
    durationInput.step = 4;
    
    // ratio: 2:3 / 3:2 / 1:1 / 16:9 / 9:16
    aspectSelect.innerHTML = `
        <option value="16:9">16:9</option>
        <option value="9:16">9:16</option>
        <option value="1:1">1:1</option>
        <option value="3:2">3:2</option>
        <option value="2:3">2:3</option>
    `;
    
    // resolution: 720P / 1080P
    resolutionSelect.innerHTML = `
        <option value="720P">720P</option>
        <option value="1080P">1080P</option>
    `;
}
```

**状态：** ✅ 完全符合

### ✅ 完整请求示例

**文档示例：**
```json
{
  "prompt": "dance",
  "model": "grok-video-3"
}
```

**当前实现生成的请求体：**
```json
{
  "prompt": "dance",
  "model": "grok-video-3",
  "ratio": "16:9",
  "resolution": "720P",
  "duration": 6
}
```

**多图参考示例：**
```json
{
  "prompt": "@img1 一只猫拿着刀追 @img2",
  "model": "grok-video-3",
  "ratio": "16:9",
  "resolution": "720P",
  "duration": 6,
  "images": [
    "https://example.com/cat.jpg",
    "https://example.com/dog.jpg"
  ]
}
```

**状态：** ✅ 完全符合

## 📊 规范符合度总结

| 检查项 | 状态 |
|--------|------|
| 端点路径 | ✅ 100% 符合 |
| 请求头 | ✅ 100% 符合 |
| 必填参数 | ✅ 100% 符合 |
| 可选参数 | ✅ 100% 符合 |
| 参数类型 | ✅ 100% 符合 |
| 参数枚举值 | ✅ 100% 符合 |
| 参数归一化 | ✅ 100% 符合（增强版） |
| 多图参考 | ✅ 100% 符合 |
| 响应格式 | ✅ 100% 符合 |
| 前端 UI | ✅ 100% 符合 |

## 🎯 增强功能（超出文档要求）

当前实现在完全符合文档规范的基础上，还提供了以下增强功能：

### 1. 智能 ratio 映射

除了文档要求的 5 个比例值，还支持：
- **像素尺寸自动映射**：`1024x1024` → `1:1`, `1280x720` → `16:9` 等
- **语义别名**：`square` → `1:1`, `landscape` → `16:9`, `portrait` → `9:16` 等
- **兼容旧格式**：`4:3` → `3:2`, `3:4` → `2:3`

### 2. 大小写容错

- `720p` / `1080p` 自动转换为 `720P` / `1080P`
- 用户输入更灵活，不需要严格区分大小写

### 3. 详细日志输出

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
[video] upstream response: {"task_id":"grok:..."}
```

### 4. 动态 UI 适配

根据选择的模型自动调整 UI：
- Grok 模型：显示 Grok 专属选项
- Kling 模型：显示 Kling 专属选项
- 其他模型：显示通用选项

## ✅ 验证结论

**当前 Grok 视频接口实现 100% 符合官方 API 文档规范，并提供了额外的增强功能以提升用户体验。**

所有参数、类型、枚举值、端点路径、请求头、响应格式均与文档完全一致。

## 🚀 使用建议

### 单图参考
```json
{
  "prompt": "一只猫在跑步",
  "model": "grok-video-3",
  "ratio": "16:9",
  "resolution": "720P",
  "duration": 6,
  "images": ["https://example.com/cat.jpg"]
}
```

### 多图参考（最多 7 张）
```json
{
  "prompt": "@img1 一只猫拿着刀追 @img2",
  "model": "grok-video-3",
  "ratio": "16:9",
  "resolution": "1080P",
  "duration": 10,
  "images": [
    "https://example.com/cat.jpg",
    "https://example.com/dog.jpg"
  ]
}
```

### 注意事项

1. **@img 标记**：使用多图参考时，prompt 中必须包含 `@img1` `@img2` 等标记
2. **图片顺序**：images 数组的顺序对应 `@img1` `@img2` ... `@img7`
3. **最多 7 张**：超过 7 张会自动截断
4. **duration 限制**：只能选择 6 或 10 秒
5. **ratio 限制**：只能选择 2:3, 3:2, 1:1, 16:9, 9:16
6. **resolution 限制**：只能选择 720P 或 1080P（大写 P）
