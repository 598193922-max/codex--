#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
获取上游支持的所有模型列表
"""
import os
import sys
import json
import urllib.request
import urllib.error
from pathlib import Path

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 加载环境变量
try:
    from dotenv import load_dotenv
    env_path = project_root / "API" / ".env"
    load_dotenv(env_path)
except ImportError:
    print("警告: 未安装 python-dotenv，尝试直接读取 .env 文件")
    env_path = project_root / "API" / ".env"
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()

def get_models():
    """获取上游支持的所有模型"""
    base_url = os.getenv("COMFLY_BASE_URL", "https://ai.comfly.org")
    api_key = os.getenv("COMFLY_API_KEY", "")

    if not api_key:
        print("错误: 未配置 COMFLY_API_KEY")
        print("请在 API/.env 文件中配置 COMFLY_API_KEY")
        return None

    print(f"正在从 {base_url} 获取模型列表...")
    print(f"API Key: {api_key[:8]}...")
    print()

    # 构造请求
    url = f"{base_url}/v1/models"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json"
    }

    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            print(f"响应状态: {response.status}")

            if response.status != 200:
                error_text = response.read().decode('utf-8')
                print(f"错误响应: {error_text[:500]}")
                return None

            data = json.loads(response.read().decode('utf-8'))

            # 保存原始响应
            output_file = project_root / "models_response.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"原始响应已保存到: {output_file}")
            print()

            # 提取模型列表
            models = data.get("data", [])
            if not models:
                print("未找到模型列表")
                return None

            print(f"找到 {len(models)} 个模型")
            print()

            # 按类型分类
            video_models = []
            image_models = []
            chat_models = []
            other_models = []

            for model in models:
                model_id = model.get("id", "")

                # 视频模型关键词
                video_keywords = [
                    "video", "grok-video", "wan", "wanx", "veo", "sora",
                    "doubao", "seedance", "sdols", "hailuo", "minimax",
                    "t2v", "i2v", "s2v", "r2v", "kf2v"
                ]

                # 图片模型关键词
                image_keywords = [
                    "image", "dall-e", "midjourney", "stable-diffusion",
                    "flux", "banana", "gpt-image"
                ]

                # 聊天模型关键词
                chat_keywords = [
                    "gpt", "claude", "gemini", "chatgpt", "o1", "o3"
                ]

                if any(kw in model_id.lower() for kw in video_keywords):
                    video_models.append(model_id)
                elif any(kw in model_id.lower() for kw in image_keywords):
                    image_models.append(model_id)
                elif any(kw in model_id.lower() for kw in chat_keywords):
                    chat_models.append(model_id)
                else:
                    other_models.append(model_id)

            # 打印分类结果
            print("=" * 80)
            print("视频模型 (Video Models)")
            print("=" * 80)
            for i, model in enumerate(sorted(video_models), 1):
                print(f"{i:3d}. {model}")
            print(f"\n共 {len(video_models)} 个视频模型")

            print("\n" + "=" * 80)
            print("图片模型 (Image Models)")
            print("=" * 80)
            for i, model in enumerate(sorted(image_models), 1):
                print(f"{i:3d}. {model}")
            print(f"\n共 {len(image_models)} 个图片模型")

            print("\n" + "=" * 80)
            print("聊天模型 (Chat Models)")
            print("=" * 80)
            for i, model in enumerate(sorted(chat_models), 1):
                print(f"{i:3d}. {model}")
            print(f"\n共 {len(chat_models)} 个聊天模型")

            if other_models:
                print("\n" + "=" * 80)
                print("其他模型 (Other Models)")
                print("=" * 80)
                for i, model in enumerate(sorted(other_models), 1):
                    print(f"{i:3d}. {model}")
                print(f"\n共 {len(other_models)} 个其他模型")

            # 生成配置建议
            print("\n" + "=" * 80)
            print("推荐配置 (data/api_providers.json)")
            print("=" * 80)

            # 选择最常用的模型
            recommended_video = []
            for model in ["grok-video-3", "wan2.6-t2v", "wan2.6-i2v", "veo3.1-fast", "veo3.1-pro"]:
                if model in video_models:
                    recommended_video.append(model)

            recommended_image = []
            for model in ["gpt-image-2", "nano-banana-2-4k", "flux-1.1-pro"]:
                if model in image_models:
                    recommended_image.append(model)

            recommended_chat = []
            for model in ["gpt-5.5", "gpt-4o", "claude-3.5-sonnet"]:
                if model in chat_models:
                    recommended_chat.append(model)

            config = {
                "video_models": recommended_video or video_models[:5],
                "image_models": recommended_image or image_models[:3],
                "chat_models": recommended_chat or chat_models[:3]
            }

            print(json.dumps(config, indent=2, ensure_ascii=False))

            # 保存分类结果
            classification_file = project_root / "models_classification.json"
            classification = {
                "video_models": sorted(video_models),
                "image_models": sorted(image_models),
                "chat_models": sorted(chat_models),
                "other_models": sorted(other_models),
                "total": len(models),
                "recommended_config": config
            }
            with open(classification_file, "w", encoding="utf-8") as f:
                json.dump(classification, f, indent=2, ensure_ascii=False)
            print(f"\n分类结果已保存到: {classification_file}")

            return classification

    except urllib.error.HTTPError as e:
        print(f"HTTP 错误 {e.code}: {e.reason}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"错误详情: {error_body[:500]}")
        except:
            pass
        return None
    except urllib.error.URLError as e:
        print(f"网络错误: {e.reason}")
        return None
    except Exception as e:
        print(f"未知错误: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("开始获取模型列表...\n")
    result = get_models()

    if result:
        print("\n完成!")
        print("\n生成的文件:")
        print("  - models_response.json (原始响应)")
        print("  - models_classification.json (分类结果)")
    else:
        print("\n获取失败")
        sys.exit(1)
