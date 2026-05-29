# 视频生成 502 错误诊断指南

## 🔍 问题描述

**症状：**
- 上游已接收请求并生成视频
- 但前端视频节点没有显示
- 控制台报错：`502 Bad Gateway`

**可能原因：**
1. 上游响应格式与预期不符
2. 视频 URL 提取失败
3. 任务状态字段不匹配
4. 响应结构嵌套层级不同

---

## 🛠️ 已添加的诊断日志

### 1. 任务轮询日志

```python
[video] task query URL: https://ai.comfly.org/v2/videos/generations/{task_id}
[video] polling task (attempt 1)...
[video] poll response status: 200
[video] poll response keys: ['task_id', 'status', 'data', ...]
[video] poll response (first 1000 chars): {...}
[video] task status: PENDING
[video] polling task (attempt 2)...
[video] poll response status: 200
[video] poll response keys: [...]
[video] task status: SUCCESS
[video] task completed successfully
```

### 2. URL 提取日志

```python
[video] extracting URLs from response...
[video] response type: <class 'dict'>
[video] response keys: ['task_id', 'status', 'data', 'result']
[video] data keys: ['videos', 'output', 'url']
[video] result keys: ['videos']
[video] output: https://example.com/video.mp4
[video] outputs: none
[video] videos: [{'url': 'https://...'}]
[video] extracted 1 video URL(s): ['https://...']
```

---

## 📋 诊断步骤

### 步骤 1：重启服务器

```bash
python main.py
```

### 步骤 2：触发视频生成

在画布中创建视频节点并生成视频。

### 步骤 3：查看控制台日志

重点关注以下日志：

#### 3.1 提交请求日志

```
[video] generation endpoint: /v2/videos/generations
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] model: grok-video-3
[video] ratio: 16:9
[video] resolution: 720P
[video] duration: 6
[video] requestURL: https://ai.comfly.org/v2/videos/generations
[video] request body keys: ['prompt', 'model', 'ratio', 'resolution', 'duration']
```

#### 3.2 上游响应日志

```
[video] upstream status: 200
[video] upstream response: {"task_id":"grok:xxx-xxx-xxx",...}
```

**检查点：**
- ✅ status 是否为 200
- ✅ 是否返回了 `task_id`

#### 3.3 任务轮询日志

```
[video] task query URL: https://ai.comfly.org/v2/videos/generations/grok:xxx
[video] polling task (attempt 1)...
[video] poll response status: 200
[video] poll response keys: ['task_id', 'status', 'data']
[video] poll response (first 1000 chars): {"task_id":"grok:xxx","status":"PENDING",...}
[video] task status: PENDING
```

**检查点：**
- ✅ 轮询 URL 是否正确
- ✅ 响应状态码是否为 200
- ✅ 响应中是否包含 `status` 字段
- ✅ `status` 的值是什么（PENDING / SUCCESS / COMPLETED / FAILED）

#### 3.4 任务完成日志

```
[video] polling task (attempt 5)...
[video] poll response status: 200
[video] poll response keys: ['task_id', 'status', 'data', 'result']
[video] poll response (first 1000 chars): {"task_id":"grok:xxx","status":"SUCCESS","data":{"videos":[{"url":"https://..."}]},...}
[video] task status: SUCCESS
[video] task completed successfully
```

**检查点：**
- ✅ 最终 status 是否为 SUCCESS 或 COMPLETED
- ✅ 响应中是否包含视频数据

#### 3.5 URL 提取日志

```
[video] extracting URLs from response...
[video] response type: <class 'dict'>
[video] response keys: ['task_id', 'status', 'data', 'result']
[video] data keys: ['videos', 'output']
[video] result keys: []
[video] output: none
[video] outputs: none
[video] videos: [{'url': 'https://example.com/video.mp4'}]
[video] extracted 1 video URL(s): ['https://example.com/video.mp4']
```

**检查点：**
- ✅ 是否找到了 `output` / `outputs` / `videos` 字段
- ✅ 是否成功提取到视频 URL
- ✅ URL 格式是否正确

---

## 🐛 常见问题及解决方案

### 问题 1：status 字段不匹配

**症状：**
```
[video] task status: 
[video] task timeout after 50 polls
```

**原因：** 上游返回的 status 字段名称或位置不同

**解决方案：**

查看日志中的 `poll response keys` 和 `poll response (first 1000 chars)`，找到实际的状态字段。

可能的字段名：
- `status`
- `state`
- `task_status`
- `data.status`

如果字段名不同，需要修改 `wait_for_video_task` 函数：

```python
# 当前代码
status = str(task_data.get("status") or raw.get("status") or "").upper()

# 如果字段名是 state
status = str(task_data.get("state") or raw.get("state") or "").upper()
```

### 问题 2：status 值不匹配

**症状：**
```
[video] task status: DONE
[video] task timeout after 50 polls
```

**原因：** 上游使用的成功状态值不在预期列表中

**当前支持的成功状态：**
- `SUCCESS`
- `COMPLETED`

**解决方案：**

如果上游使用其他值（如 `DONE`, `FINISHED`, `SUCCEED`），需要添加到列表：

```python
if status in {"SUCCESS", "COMPLETED", "DONE", "FINISHED"}:
    return raw
```

### 问题 3：视频 URL 提取失败

**症状：**
```
[video] extracted 0 video URL(s): none
502 Bad Gateway: 视频生成成功但没有返回视频
```

**原因：** 响应结构与 `video_output_urls` 函数预期不符

**解决方案：**

查看日志中的响应结构，找到视频 URL 的实际位置。

**当前支持的字段路径：**
```python
data.output          # 单个 URL 字符串
data.outputs[]       # URL 数组
data.videos[]        # 视频对象数组
data.videos[].url
data.videos[].video_url
data.videos[].output
result.videos[]
raw.output
raw.outputs[]
raw.videos[]
```

**示例：如果 URL 在 `data.video_url`**

需要修改 `video_output_urls` 函数：

```python
# 在函数中添加
video_url = data.get("video_url") or raw.get("video_url")
if isinstance(video_url, str) and video_url:
    urls.append(video_url)
```

### 问题 4：响应嵌套层级不同

**症状：**
```
[video] response keys: ['code', 'message', 'data']
[video] data keys: ['task_id', 'status', 'result']
[video] result keys: ['video_url']
[video] extracted 0 video URL(s): none
```

**原因：** 视频 URL 在 `data.result.video_url`，但当前代码没有检查这个路径

**解决方案：**

修改 `video_output_urls` 函数，添加对 `data.result.video_url` 的支持：

```python
# 在函数中添加
if result:
    video_url = result.get("video_url") or result.get("url")
    if isinstance(video_url, str) and video_url:
        urls.append(video_url)
```

---

## 📝 提供诊断信息

如果问题仍未解决，请提供以下日志信息：

### 1. 完整的轮询日志

从第一次轮询到最后一次轮询的所有日志，特别是：
```
[video] poll response keys: [...]
[video] poll response (first 1000 chars): {...}
[video] task status: ...
```

### 2. URL 提取日志

```
[video] extracting URLs from response...
[video] response keys: [...]
[video] data keys: [...]
[video] result keys: [...]
[video] output: ...
[video] videos: ...
[video] extracted X video URL(s): [...]
```

### 3. 错误信息

完整的 502 错误信息。

---

## 🔧 快速修复模板

根据日志信息，可以快速定位问题并修复：

### 修复 1：添加新的 status 值

```python
# main.py 第 2573 行附近
if status in {"SUCCESS", "COMPLETED", "YOUR_STATUS_HERE"}:
    return raw
```

### 修复 2：添加新的 URL 字段

```python
# main.py 第 2511 行附近，video_output_urls 函数中
# 在 urls = [] 之后添加
your_field = data.get("your_field") or raw.get("your_field")
if isinstance(your_field, str) and your_field:
    urls.append(your_field)
```

### 修复 3：修改 status 字段名

```python
# main.py 第 2572 行附近
status = str(task_data.get("YOUR_FIELD_NAME") or raw.get("YOUR_FIELD_NAME") or "").upper()
```

---

## ✅ 验证修复

修改代码后：

1. **重启服务器**
   ```bash
   python main.py
   ```

2. **重新生成视频**

3. **查看日志**
   - 确认 status 被正确识别
   - 确认 URL 被成功提取
   - 确认视频显示在节点上

---

## 📞 需要帮助？

请提供：
1. 完整的控制台日志（从请求提交到错误发生）
2. 上游 API 文档（如果有）
3. 实际的响应 JSON 示例

我会根据这些信息提供精确的修复方案。
