#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试路由是否正确注册"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from main import app

    print("=" * 60)
    print("检查 FastAPI 路由注册情况")
    print("=" * 60)

    # 获取所有路由
    routes = []
    for route in app.routes:
        if hasattr(route, 'path') and hasattr(route, 'methods'):
            routes.append({
                'path': route.path,
                'methods': list(route.methods) if route.methods else [],
                'name': route.name if hasattr(route, 'name') else ''
            })

    # 查找 canvas-video 路由
    canvas_video_routes = [r for r in routes if 'canvas-video' in r['path']]

    if canvas_video_routes:
        print("\n✓ 找到 /api/canvas-video 路由:")
        for route in canvas_video_routes:
            print(f"  路径: {route['path']}")
            print(f"  方法: {route['methods']}")
            print(f"  名称: {route['name']}")
    else:
        print("\n✗ 未找到 /api/canvas-video 路由")
        print("\n所有 /api/ 路由:")
        api_routes = [r for r in routes if r['path'].startswith('/api/')]
        for route in sorted(api_routes, key=lambda x: x['path'])[:30]:
            print(f"  {route['path']} - {route['methods']}")

    print("\n" + "=" * 60)
    print(f"总共 {len(routes)} 个路由")
    print("=" * 60)

except Exception as e:
    print(f"\n✗ 错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
