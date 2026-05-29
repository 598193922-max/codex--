# API Key 和 Token 混淆问题诊断指南

## 🔍 问题描述

**症状：**
- 后台调用视频模型时使用的 API Key 与预期不符
- Token 计费混乱，扣费到错误的账户
- 不同模型使用了错误的 Provider

**可能原因：**
1. Provider ID 解析错误
2. 环境变量名称冲突
3. 前端传递的 provider_id 不正确
4. 多个 Provider 使用了相同的环境变量名

---

## 🛠️ 已添加的诊断日志

### 1. 视频生成入口日志

```python
[video] ========== 视频生成请求开始 ==========
[video] payload.provider_id: comfly
[video] resolved provider id: comfly
[video] resolved provider name: Comfly
[video] payload.model: grok-video-3
[video] API Key 环境变量名: COMFLY_API_KEY
[video] API Key 是否存在: 是
[video] API Key 前缀: sk-xxxxx...
```

### 2. API Headers 构造日志

```python
[api_headers] provider: Comfly (id: comfly)
[api_headers] key_env: COMFLY_API_KEY
[api_headers] api_key exists: True
[api_headers] api_key prefix: sk-xxxxx...
```

---

## 📋 诊断步骤

### 步骤 1：重启服务器

```bash
python main.py
```

### 步骤 2：触发视频生成

在画布中选择不同的模型生成视频。

### 步骤 3：查看日志并对比

#### 3.1 检查 Provider 解析

```
[video] payload.provider_id: comfly
[video] resolved provider id: comfly
[video] resolved provider name: Comfly
```

**检查点：**
- ✅ `payload.provider_id` 是否是你选择的 Provider
- ✅ `resolved provider id` 是否与 `payload.provider_id` 一致
- ✅ `resolved provider name` 是否正确

**常见问题：**
- ❌ `payload.provider_id` 为空或 `undefined` → 前端未正确传递
- ❌ `resolved provider id` 与 `payload.provider_id` 不一致 → Provider 解析逻辑错误

#### 3.2 检查模型选择

```
[video] payload.model: grok-video-3
```

**检查点：**
- ✅ 模型名称是否正确
- ✅ 模型是否属于当前 Provider

**常见问题：**
- ❌ 模型名称错误 → 前端传递错误
- ❌ 模型不属于当前 Provider → 配置错误

#### 3.3 检查 API Key 环境变量

```
[video] API Key 环境变量名: COMFLY_API_KEY
[video] API Key 是否存在: 是
[video] API Key 前缀: sk-xxxxx...
```

**检查点：**
- ✅ 环境变量名是否正确（格式：`{PROVIDER_ID}_API_KEY`）
- ✅ API Key 是否存在
- ✅ API Key 前缀是否正确

**常见问题：**
- ❌ 环境变量名错误 → `provider_key_env` 函数逻辑错误
- ❌ API Key 不存在 → 未在 `.env` 中配置
- ❌ API Key 前缀错误 → 使用了错误的 Key

#### 3.4 检查 API Headers 构造

```
[api_headers] provider: Comfly (id: comfly)
[api_headers] key_env: COMFLY_API_KEY
[api_headers] api_key exists: True
[api_headers] api_key prefix: sk-xxxxx...
```

**检查点：**
- ✅ Provider 信息是否与视频生成入口一致
- ✅ 环境变量名是否一致
- ✅ API Key 前缀是否一致

**常见问题：**
- ❌ Provider 信息不一致 → 中间过程修改了 Provider
- ❌ API Key 前缀不一致 → 使用了错误的 Key

---

## 🐛 常见问题及解决方案

### 问题 1：Provider ID 解析错误

**症状：**
```
[video] payload.provider_id: comfly
[video] resolved provider id: default
```

**原因：** `get_api_provider` 函数未找到对应的 Provider，返回了默认值

**解决方案：**

检查 `data/api_providers.json` 中是否存在该 Provider：

```json
[
  {
    "id": "comfly",
    "name": "Comfly",
    "base_url": "https://ai.comfly.org",
    "video_models": ["grok-video-3", "kling-v1"]
  }
]
```

### 问题 2：环境变量名称冲突

**症状：**
```
[video] API Key 环境变量名: COMFLY_API_KEY
[api_headers] key_env: OPENAI_API_KEY
```

**原因：** 不同的代码路径使用了不同的环境变量名

**解决方案：**

检查 `provider_key_env` 函数：

```python
def provider_key_env(provider_id):
    return f"{provider_id.upper()}_API_KEY"
```

确保所有地方都使用这个函数，而不是硬编码环境变量名。

### 问题 3：前端传递错误的 provider_id

**症状：**
```
[video] payload.provider_id: undefined
[video] resolved provider id: comfly
```

**原因：** 前端未正确传递 `provider_id`，后端使用了默认值

**解决方案：**

检查前端代码，确保在调用 `/api/canvas-video` 时传递了正确的 `provider_id`：

```javascript
const response = await fetch('/api/canvas-video', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    provider_id: node.apiProvider,  // 确保这个值正确
    model: node.model,
    prompt: node.prompt,
    // ...
  })
});
```

### 问题 4：多个 Provider 使用相同的 API Key

**症状：**
```
[video] payload.provider_id: provider_a
[video] API Key 前缀: sk-xxxxx...

[video] payload.provider_id: provider_b
[video] API Key 前缀: sk-xxxxx...  # 相同的 Key
```

**原因：** 两个 Provider 配置了相同的环境变量名，或者环境变量指向了同一个 Key

**解决方案：**

检查 `.env` 文件，确保每个 Provider 有独立的 API Key：

```bash
COMFLY_API_KEY=sk-comfly-xxxxx
OPENAI_API_KEY=sk-openai-xxxxx
PROVIDER_A_API_KEY=sk-provider-a-xxxxx
PROVIDER_B_API_KEY=sk-provider-b-xxxxx
```

### 问题 5：模型与 Provider 不匹配

**症状：**
```
[video] payload.provider_id: comfly
[video] payload.model: gpt-4-vision
[video] upstream status: 400
[video] upstream response: {"error": "model not found"}
```

**原因：** 选择的模型不属于当前 Provider

**解决方案：**

检查 `data/api_providers.json`，确保模型在 Provider 的 `video_models` 列表中：

```json
{
  "id": "comfly",
  "video_models": [
    "grok-video-3",
    "kling-v1",
    "kling-v1-5",
    "kling-v1-6"
  ]
}
```

如果模型不在列表中，需要：
1. 添加到 `video_models` 列表
2. 或在前端选择正确的 Provider

---

## 📊 完整日志示例

### 正确的日志（无混淆）

```
[video] ========== 视频生成请求开始 ==========
[video] payload.provider_id: comfly
[video] resolved provider id: comfly
[video] resolved provider name: Comfly
[video] payload.model: grok-video-3
[video] API Key 环境变量名: COMFLY_API_KEY
[video] API Key 是否存在: 是
[video] API Key 前缀: sk-comfly...

[video] generation endpoint: /v2/videos/generations
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] model: grok-video-3

[api_headers] provider: Comfly (id: comfly)
[api_headers] key_env: COMFLY_API_KEY
[api_headers] api_key exists: True
[api_headers] api_key prefix: sk-comfly...

[video] upstream status: 200
[video] upstream response: {"task_id":"..."}
```

### 错误的日志（有混淆）

```
[video] ========== 视频生成请求开始 ==========
[video] payload.provider_id: comfly
[video] resolved provider id: comfly
[video] resolved provider name: Comfly
[video] payload.model: grok-video-3
[video] API Key 环境变量名: COMFLY_API_KEY
[video] API Key 是否存在: 是
[video] API Key 前缀: sk-comfly...

[video] generation endpoint: /v2/videos/generations
[video] apiProvider: comfly
[video] baseURL: https://ai.comfly.org
[video] model: grok-video-3

[api_headers] provider: OpenAI (id: openai)  # ❌ Provider 变了！
[api_headers] key_env: OPENAI_API_KEY        # ❌ 环境变量名变了！
[api_headers] api_key exists: True
[api_headers] api_key prefix: sk-openai...   # ❌ API Key 变了！

[video] upstream status: 401
[video] upstream response: {"error": "invalid api key"}
```

---

## 🔧 修复建议

### 1. 确保 Provider 一致性

在整个请求生命周期中，Provider 对象应该保持不变：

```python
# ✅ 正确：始终使用同一个 provider 对象
provider = get_api_provider(payload.provider_id)
api_key = os.getenv(provider_key_env(provider["id"]), "")
headers = api_headers(provider=provider)

# ❌ 错误：重新获取 provider 可能导致不一致
provider1 = get_api_provider(payload.provider_id)
api_key = os.getenv(provider_key_env(provider1["id"]), "")
provider2 = get_api_provider(payload.provider_id)  # 可能返回不同的对象
headers = api_headers(provider=provider2)
```

### 2. 使用统一的环境变量命名

所有地方都使用 `provider_key_env` 函数：

```python
# ✅ 正确
key_env = provider_key_env(provider["id"])
api_key = os.getenv(key_env, "")

# ❌ 错误：硬编码
api_key = os.getenv("COMFLY_API_KEY", "")
```

### 3. 前端传递正确的 provider_id

确保前端在调用 API 时传递了正确的 `provider_id`：

```javascript
// ✅ 正确
body: JSON.stringify({
  provider_id: node.apiProvider,  // 从节点获取
  model: node.model,
  // ...
})

// ❌ 错误：硬编码或使用错误的字段
body: JSON.stringify({
  provider_id: 'comfly',  // 硬编码
  model: node.model,
  // ...
})
```

---

## 📝 提供诊断信息

如果问题仍未解决，请提供以下日志：

1. **完整的视频生成日志**（从 `========== 视频生成请求开始 ==========` 到请求结束）
2. **`.env` 文件中的环境变量名**（不要提供完整的 Key，只提供变量名和前缀）
3. **`data/api_providers.json` 的内容**
4. **前端调用 API 的代码片段**

---

## ✅ 验证修复

修改后，日志应该显示：

```
[video] ========== 视频生成请求开始 ==========
[video] payload.provider_id: comfly
[video] resolved provider id: comfly
[video] API Key 环境变量名: COMFLY_API_KEY
[video] API Key 前缀: sk-comfly...

[api_headers] provider: Comfly (id: comfly)
[api_headers] key_env: COMFLY_API_KEY
[api_headers] api_key prefix: sk-comfly...

# ✅ Provider 和 API Key 始终一致
```

**现在请重启服务器，重新生成视频，并把完整的日志发给我！**
