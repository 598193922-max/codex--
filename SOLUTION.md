# 视频生成图片上传问题 - 完整解决方案

## 📊 问题分析

### 从日志分析出的问题

#### 日志1：图片上传成功，但路由返回404
```
正在上传图片到 APIMart: ai_ref_26c221a5215b.png (8976796 bytes)
APIMart 图片上传成功 (/v1/files): https://files.closeai.fans/...
INFO: 192.168.1.6:54641 - "POST /api/canvas-video HTTP/1.1" 404 Not Found
```

**分析：**
- ✅ 图片上传逻辑正确（成功读取文件并上传）
- ✅ 返回了有效的URL
- ❌ 但是 `/api/canvas-video` 路由返回404

**结论：** 不是上传逻辑的问题，而是路由注册的问题。

#### 日志2：SSL证书问题
```
httpcore.ReadTimeout
httpcore.ConnectError
CRYPT_E_REVOCATION_OFFLINE
```

**分析：** Windows SSL 证书吊销检查失败

**已修复：**
- 禁用SSL验证：`httpx.AsyncClient(verify=False)`
- 增加超时时间：60秒 → 180秒

## ✅ 已完成的修改

### 1. 图片上传逻辑（main.py）

**文件：** `main.py`

**修改位置：** 第1470-1555行 `upload_image_for_apimart` 函数

**修改内容：**
1. ✅ 多端点尝试机制（`/v1/files`, `/v1/uploads/images`, `/v2/files`）
2. ✅ 正确读取本地文件内容（使用 `apimart_upload_file_payload`）
3. ✅ 详细的错误日志和堆栈跟踪
4. ✅ 增加超时时间到180秒
5. ✅ 返回详细的错误信息

**代码逻辑：**
```python
# 1. 解析路径
path = output_file_from_url(ref_url)  # /assets/input/xxx.png → D:\AI\zhongzhou1.2\assets\input\xxx.png

# 2. 检查文件存在
if not os.path.exists(path):
    return "", f"文件不存在: {path}"

# 3. 读取文件内容
filename, content, ct = apimart_upload_file_payload(path)  # 读取文件字节

# 4. 上传文件内容（不是路径字符串）
files = {"file": (filename, content, ct)}
resp = await client.post(upload_url, files=files, ...)
```

### 2. SSL证书问题修复（main.py）

**修改位置：** 第2604行

**修改内容：**
```python
# 修改前
async with httpx.AsyncClient(timeout=VIDEO_POLL_TIMEOUT) as client:

# 修改后
async with httpx.AsyncClient(timeout=VIDEO_POLL_TIMEOUT, verify=False) as client:
```

### 3. 创建的辅助文件

1. **start.bat** - Windows启动脚本（自动清除缓存）
2. **start.sh** - Linux/Mac启动脚本
3. **test_routes.py** - 路由测试脚本

## 🔍 当前问题：路由404

### 问题描述

即使图片上传成功，`/api/canvas-video` 仍然返回404。

### 可能的原因

1. **Python缓存问题**：`__pycache__` 导致加载旧代码
2. **多个Python进程**：旧进程还在运行
3. **端口被占用**：其他程序占用了3000端口

### 解决步骤

#### 步骤1：完全停止所有Python进程

```bash
# Windows
taskkill /F /IM python.exe

# 或者找到占用3000端口的进程
netstat -ano | findstr :3000
taskkill /F /PID <进程ID>
```

#### 步骤2：清除所有缓存

```bash
# 使用提供的脚本
start.bat

# 或者手动清除
rm -rf __pycache__
del /s /q *.pyc
```

#### 步骤3：测试路由注册

```bash
python test_routes.py
```

**预期输出：**
```
✓ 找到 /api/canvas-video 路由:
  路径: /api/canvas-video
  方法: ['POST']
  名称: canvas_video
```

#### 步骤4：启动服务器

```bash
# 使用启动脚本（推荐）
start.bat

# 或者直接启动
python main.py
```

#### 步骤5：验证路由可用

```bash
curl -X POST http://127.0.0.1:3000/api/canvas-video \
  -H "Content-Type: application/json" \
  -d '{"prompt":"test"}'
```

**预期结果：** 应该返回验证错误（不是404）

## 📝 代码验证

### 图片上传逻辑是否正确？

✅ **是的**，从日志可以看到：
```
正在上传图片到 APIMart: ai_ref_26c221a5215b.png (8976796 bytes)
APIMart 图片上传成功 (/v1/files): https://files.closeai.fans/...
```

这证明：
1. ✅ 文件路径正确解析
2. ✅ 文件内容正确读取（8976796 bytes）
3. ✅ 文件成功上传到远程服务器
4. ✅ 返回了有效的URL

### 为什么还是失败？

**不是上传的问题**，而是：
1. 第一次请求：图片上传成功，但路由返回404
2. 第二次请求：可能因为缓存或进程问题，路由仍然404

## 🎯 最终解决方案

### 方案A：使用启动脚本（推荐）

1. 停止所有Python进程
2. 运行 `start.bat`
3. 测试视频生成

### 方案B：手动清理

1. 停止服务器：`Ctrl + C`
2. 杀死所有Python进程：`taskkill /F /IM python.exe`
3. 清除缓存：`rm -rf __pycache__`
4. 测试路由：`python test_routes.py`
5. 启动服务器：`python main.py`
6. 测试视频生成

### 方案C：检查端口占用

```bash
# 查找占用3000端口的进程
netstat -ano | findstr :3000

# 如果有其他进程占用，杀掉它
taskkill /F /PID <进程ID>

# 重新启动
python main.py
```

## 📊 修改文件清单

1. **main.py**
   - 第1470-1555行：`upload_image_for_apimart` 函数（增加日志和错误处理）
   - 第1509行：增加超时时间到180秒
   - 第1537-1542行：增加异常日志
   - 第2604行：禁用SSL验证

2. **start.bat**（新建）
   - Windows启动脚本

3. **start.sh**（新建）
   - Linux/Mac启动脚本

4. **test_routes.py**（新建）
   - 路由测试脚本

## 🔧 下一步

1. **立即执行：** 使用 `start.bat` 重启服务器
2. **验证路由：** 运行 `python test_routes.py`
3. **测试上传：** 尝试视频生成
4. **查看日志：** 确认是否还有404错误

如果仍然有问题，请提供：
- `python test_routes.py` 的输出
- 服务器启动时的完整日志
- 视频生成时的完整日志
