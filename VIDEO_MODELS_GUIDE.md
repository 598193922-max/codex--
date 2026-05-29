# 视频模型完整配置指南

## 📋 上游支持的视频模型列表

根据上游 API 错误信息，以下是**实际支持**的视频模型：

### Wan 系列（可立即使用）
```
wan2.2-i2v-plus          # Wan 2.2 图生视频 Plus
wan2.2-i2v-flash         # Wan 2.2 图生视频 Flash
wan2.2-t2v-plus          # Wan 2.2 文生视频 Plus
wanx2.1-i2v-plus         # Wan X 2.1 图生视频 Plus
wanx2.1-i2v-turbo        # Wan X 2.1 图生视频 Turbo
wanx2.1-t2v-plus         # Wan X 2.1 文生视频 Plus
wanx2.1-t2v-turbo        # Wan X 2.1 文生视频 Turbo
wanx2.1-kf2v-plus        # Wan X 2.1 关键帧生视频 Plus
wan2.5-i2v-preview       # Wan 2.5 图生视频 Preview
wan2.5-t2v-preview       # Wan 2.5 文生视频 Preview
wan2.6-t2v               # Wan 2.6 文生视频 ✅ 已配置
wan2.6-i2v               # Wan 2.6 图生视频 ✅ 已配置
wan2.6-r2v               # Wan 2.6 参考生视频
```

### Doubao 系列（抖音豆包）
```
doubao-seedance-1-0-pro-250528
doubao-seedance-1-0-lite-t2v-250428
doubao-seedance-1-0-lite-i2v-250428
doubao-seedance-1-0-pro-fast-251015
doubao-seedance-1-5-pro-251215
doubao-seedance-2-0-fast-260128
doubao-seedance-2-0-260128
```

### SDOLS 系列
```
sdols-2.0                # SDOLS 2.0
sdols-2.0-fast           # SDOLS 2.0 Fast
```

### VEO 系列（Google）
```
veo2                     # VEO 2
veo2-fast                # VEO 2 Fast
veo2-fast-frames         # VEO 2 Fast Frames
veo2-fast-components     # VEO 2 Fast Components
veo2-pro                 # VEO 2 Pro
veo3                     # VEO 3
veo3-fast                # VEO 3 Fast
veo3-fast-frames         # VEO 3 Fast Frames
veo3-pro                 # VEO 3 Pro
veo3-pro-frames          # VEO 3 Pro Frames
veo3.1                   # VEO 3.1
veo3.1-pro               # VEO 3.1 Pro ✅ 已配置
veo3.1-components        # VEO 3.1 Components
veo3.1-fast              # VEO 3.1 Fast ✅ 已配置
veo3.1-fast-4k           # VEO 3.1 Fast 4K
veo3.1-4k                # VEO 3.1 4K
veo3.1-pro-4k            # VEO 3.1 Pro 4K
veo3.1-components-4k     # VEO 3.1 Components 4K
veo3.1-lite              # VEO 3.1 Lite
veo3.1-lite-4k           # VEO 3.1 Lite 4K
veo3.1-lite-components   # VEO 3.1 Lite Components
veo3.1-lite-components-4k # VEO 3.1 Lite Components 4K
```

### Sora 系列（OpenAI）
```
sora_video2              # Sora Video 2
sora-2                   # Sora 2
sora-2-pro               # Sora 2 Pro
sora-2-vip               # Sora 2 VIP
```

### GPT Video 系列
```
gpt-video-2              # GPT Video 2
gpt-video-2-pro          # GPT Video 2 Pro
```

### Grok 系列（xAI）
```
grok-video-3             # Grok Video 3 ✅ 已配置
```

### MiniMax Hailuo 系列（海螺）
```
MiniMax-Hailuo-2.3       # 海螺 2.3
MiniMax-Hailuo-2.3-Fast  # 海螺 2.3 Fast
MiniMax-Hailuo-02        # 海螺 02
```

### T2V/I2V/S2V 系列
```
T2V-01-Director          # 文生视频 01 Director
T2V-01                   # 文生视频 01
I2V-01-Director          # 图生视频 01 Director
I2V-01-live              # 图生视频 01 Live
I2V-01                   # 图生视频 01
S2V-01                   # 声音生视频 01
```

---

## 🔧 当前配置

**文件：** `data/api_providers.json`

```json
{
  "id": "comfly",
  "name": "Comfly",
  "base_url": "https://ai.comfly.org",
  "video_models": [
    "grok-video-3",
    "wan2.6-t2v",
    "wan2.6-i2v",
    "veo3.1-fast",
    "veo3.1-pro"
  ]
}
```

---

## 📊 推荐配置

根据模型特点和使用场景，推荐以下配置：

### 方案 1：精简配置（当前）
```json
"video_models": [
  "grok-video-3",      // Grok 视频，支持多图参考
  "wan2.6-t2v",        // Wan 文生视频
  "wan2.6-i2v",        // Wan 图生视频
  "veo3.1-fast",       // VEO 快速
  "veo3.1-pro"         // VEO 高质量
]
```

### 方案 2：全面配置
```json
"video_models": [
  "grok-video-3",
  "wan2.6-t2v",
  "wan2.6-i2v",
  "wan2.6-r2v",
  "veo3.1-fast",
  "veo3.1-pro",
  "veo3.1-4k",
  "sora-2",
  "sora-2-pro",
  "MiniMax-Hailuo-2.3",
  "doubao-seedance-2-0"
]
```

### 方案 3：高性能配置
```json
"video_models": [
  "grok-video-3",
  "wan2.6-t2v",
  "veo3.1-fast",
  "veo3.1-fast-4k",
  "sora-2",
  "MiniMax-Hailuo-2.3-Fast",
  "doubao-seedance-2-0-fast"
]
```

---

## 🎯 模型选择建议

### 按用途选择

| 用途 | 推荐模型 | 特点 |
|------|---------|------|
| **文生视频** | `wan2.6-t2v`, `veo3.1-fast` | 快速生成，质量好 |
| **图生视频** | `wan2.6-i2v`, `grok-video-3` | 支持参考图片 |
| **多图参考** | `grok-video-3` | 最多支持 7 张参考图 |
| **高质量** | `veo3.1-pro`, `sora-2-pro` | 质量最高，速度较慢 |
| **4K 分辨率** | `veo3.1-4k`, `veo3.1-pro-4k` | 支持 4K 输出 |
| **快速生成** | `veo3.1-fast`, `wan2.6-t2v` | 速度快，质量中等 |

### 按价格选择

| 价格档位 | 推荐模型 |
|---------|---------|
| **经济型** | `wan2.6-t2v`, `veo3.1-fast` |
| **标准型** | `grok-video-3`, `wan2.6-i2v` |
| **高端型** | `veo3.1-pro`, `sora-2-pro` |

---

## 📝 接口格式

### Grok / Wan 模型格式

**端点：** `POST /v2/videos/generations`

**请求体：**
```json
{
  "prompt": "一只猫在跑步",
  "model": "grok-video-3",
  "ratio": "16:9",
  "resolution": "720P",
  "duration": 6,
  "images": [
    "https://example.com/image1.jpg",
    "https://example.com/image2.jpg"
  ]
}
```

**参数说明：**
- `prompt`: 提示词（必填）
- `model`: 模型名称（必填）
- `ratio`: 画面比例，可选 `2:3`, `3:2`, `1:1`, `16:9`, `9:16`
- `resolution`: 分辨率，可选 `720P`, `1080P`
- `duration`: 时长，可选 `6`, `10`（秒）
- `images`: 参考图片数组，最多 7 张（可选）

### VEO 模型格式

**端点：** `POST /v2/videos/generations`

**请求体：**
```json
{
  "prompt": "一只猫在跑步",
  "model": "veo3.1-fast",
  "aspect_ratio": "16:9",
  "resolution": "1080p",
  "duration": 8,
  "image_urls": [
    "https://example.com/image1.jpg"
  ]
}
```

**参数说明：**
- `prompt`: 提示词（必填）
- `model`: 模型名称（必填）
- `aspect_ratio`: 画面比例，可选 `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`
- `resolution`: 分辨率，可选 `480p`, `720p`, `1080p`, `780P`
- `duration`: 时长（秒）
- `image_urls`: 参考图片数组，最多 3 张（可选）

---

## 🔄 如何添加新模型

### 步骤 1：更新配置文件

编辑 `data/api_providers.json`：

```json
{
  "video_models": [
    "grok-video-3",
    "wan2.6-t2v",
    "wan2.6-i2v",
    "veo3.1-fast",
    "veo3.1-pro",
    "sora-2",              // 新增
    "MiniMax-Hailuo-2.3"   // 新增
  ]
}
```

### 步骤 2：重启服务器

```bash
python main.py
```

### 步骤 3：刷新浏览器

按 `Ctrl + F5` 强制刷新。

### 步骤 4：测试新模型

在视频节点中选择新模型并生成视频。

---

## ⚠️ 注意事项

### 1. 模型名称必须精确匹配

❌ **错误：**
```json
"video_models": ["kling-v1", "kling-v1-5"]  // 上游不支持
```

✅ **正确：**
```json
"video_models": ["wan2.6-t2v", "grok-video-3"]  // 上游支持
```

### 2. 不同模型使用不同的参数格式

- **Grok/Wan 模型：** 使用 `ratio`, `resolution`, `duration`, `images`
- **VEO 模型：** 使用 `aspect_ratio`, `resolution`, `duration`, `image_urls`

代码会自动识别模型类型并使用正确的格式。

### 3. 图片数量限制

- **Grok 模型：** 最多 7 张参考图
- **Wan 模型：** 最多 7 张参考图
- **VEO 模型：** 最多 3 张参考图

### 4. 时长限制

- **Grok/Wan 模型：** 6 秒或 10 秒
- **VEO 模型：** 通常 8 秒

---

## 🐛 常见问题

### 问题 1：模型不在列表中

**错误信息：**
```
invalid field: json_path/input_data.model, (kling-v1) not in [wan2.6-t2v, grok-video-3, ...]
```

**解决方案：**
检查模型名称是否在上游支持列表中，如果不在，更换为支持的模型。

### 问题 2：参数格式错误

**错误信息：**
```
invalid field: json_path/input_data.ratio
```

**解决方案：**
确认模型使用的参数格式，Grok/Wan 使用 `ratio`，VEO 使用 `aspect_ratio`。

### 问题 3：图片数量超限

**错误信息：**
```
too many images
```

**解决方案：**
减少参考图片数量，Grok/Wan 最多 7 张，VEO 最多 3 张。

---

## 📞 获取最新模型列表

使用 Models 接口获取最新的可用模型：

**端点：** `GET /v1/models`

**请求头：**
```
Authorization: Bearer YOUR_API_KEY
```

**响应示例：**
```json
{
  "data": [
    {
      "id": "grok-video-3",
      "object": "model",
      "created": 1626777600,
      "owned_by": "custom"
    },
    {
      "id": "wan2.6-t2v",
      "object": "model",
      "created": 1626777600,
      "owned_by": "custom"
    }
  ],
  "success": true
}
```

---

## ✅ 验证配置

配置完成后，检查以下内容：

1. ✅ 模型名称在上游支持列表中
2. ✅ 前端显示正确的模型列表
3. ✅ 选择模型后 UI 正确调整
4. ✅ 生成视频返回 200 OK
5. ✅ 视频正常显示在节点上

---

**当前配置已包含最常用的 5 个模型，可以立即使用！如需添加更多模型，请参考本文档的"如何添加新模型"部分。**
