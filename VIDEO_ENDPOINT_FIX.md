# 视频生成端点路径修复

## 🐛 问题描述

视频生成接口报错：
```
上游视频接口错误：
{"error":{"message":"Invalid URL (POST /v1/videos/generations), 
you may need [POST /v1/video/generations, POST /v1/images/generations, POST /v2/videos/generations]"}}
```

**根本原因：** 代码使用了错误的端点路径 `/v1/videos/generations`（复数），而上游API要求使用 `/v1/video/generations`（单数）。

## ✅ 修复内容

### 修改的文件

**文件：** `main.py`

**修改位置：** 第2599-2602行

### 修改前

```python
is_apimart = is_apimart_provider(provider)
submit_url = f"{base_url}/videos/generations" if is_apimart and base_url.endswith("/v1") else f"{base_url}/v1/videos/generations" if is_apimart else f"{base_url}/v2/videos/generations"
requested_model = selected_model(payload.model, "veo3-fast")
is_veo31 = is_apimart and is_apimart_veo31_model(requested_model)
```

**问题：**
- APIMart使用了错误的路径 `/v1/videos/generations`（复数）
- 应该使用 `/v1/video/generations`（单数）

### 修改后

```python
is_apimart = is_apimart_provider(provider)
# 视频生成端点：优先使用环境变量，否则根据提供商类型选择
video_endpoint = os.getenv("VIDEO_GENERATION_ENDPOINT", "")
if not video_endpoint:
    # APIMart: /v1/video/generations (注意是单数 video)
    # 其他: /v2/videos/generations
    if is_apimart:
        video_endpoint = "/video/generations" if base_url.endswith("/v1") else "/v1/video/generations"
    else:
        video_endpoint = "/v2/videos/generations"
submit_url = f"{base_url}{video_endpoint}" if video_endpoint.startswith("/") else f"{base_url}/{video_endpoint}"
print(f"视频生成端点: {submit_url.replace(api_key, '***') if api_key and api_key in submit_url else submit_url}")
requested_model = selected_model(payload.model, "veo3-fast")
is_veo31 = is_apimart and is_apimart_veo31_model(requested_model)
```

**改进：**
1. ✅ 修复了路径：`/v1/videos/generations` → `/v1/video/generations`
2. ✅ 支持环境变量配置：`VIDEO_GENERATION_ENDPOINT`
3. ✅ 增加了调试日志：打印最终请求的端点（隐藏API Key）
4. ✅ 保持了对非APIMart提供商的支持：`/v2/videos/generations`

## 🎯 使用方法

### 默认行为

不需要任何配置，代码会自动选择正确的端点：
- **APIMart提供商：** `/v1/video/generations`（单数）
- **其他提供商：** `/v2/videos/generations`（复数）

### 自定义端点（可选）

如果需要使用自定义端点，可以设置环境变量：

**Windows:**
```bash
set VIDEO_GENERATION_ENDPOINT=/v1/video/generations
```

**Linux/Mac:**
```bash
export VIDEO_GENERATION_ENDPOINT=/v1/video/generations
```

**或在 .env 文件中：**
```
VIDEO_GENERATION_ENDPOINT=/v1/video/generations
```

## 📊 测试验证

### 启动服务器

```bash
python main.py
```

### 预期日志

启动后，当你尝试生成视频时，应该看到：

```
视频生成端点: https://ai.comfly.org/v1/video/generations
正在上传图片到 APIMart: xxx.png (8976796 bytes)
APIMart 图片上传成功 (/v1/files): https://files.closeai.fans/...
INFO: 192.168.1.6:xxxxx - "POST /api/canvas-video HTTP/1.1" 200 OK
```

**关键点：**
- ✅ 端点路径是 `/v1/video/generations`（单数）
- ✅ 不再出现 "Invalid URL" 错误

## 🔍 相关端点说明

### 视频生成端点

| 提供商 | 端点路径 | 说明 |
|--------|---------|------|
| APIMart | `/v1/video/generations` | 单数 video |
| 其他 | `/v2/videos/generations` | 复数 videos |

### 任务查询端点

| 提供商 | 端点路径 | 说明 |
|--------|---------|------|
| APIMart | `/v1/tasks/{task_id}` | RESTful风格 |
| 其他 | `/v2/videos/generations/{task_id}` | RESTful风格 |

### 图片生成端点（未修改）

| 提供商 | 端点路径 | 说明 |
|--------|---------|------|
| 所有 | `/v1/images/generations` | 保持不变 |

## ⚠️ 注意事项

1. **不影响图片生成：** 此修复只影响视频生成接口，图片生成接口保持不变
2. **保留所有修复：** 之前的图片上传逻辑、SSL修复、nano-banana模型修复都保留
3. **向后兼容：** 如果环境变量未设置，使用默认的正确路径

## 📝 修改文件清单

1. **main.py**
   - 第2599-2611行：修复视频生成端点路径
   - 增加环境变量支持：`VIDEO_GENERATION_ENDPOINT`
   - 增加调试日志：打印最终端点（隐藏API Key）

## 🚀 下一步

1. **重启服务器：** `python main.py`
2. **测试视频生成：** 在浏览器中尝试生成视频
3. **查看日志：** 确认端点路径正确

如果仍然有问题，请检查：
- 网络连接是否正常
- API Key是否正确配置
- 上游服务是否可用
