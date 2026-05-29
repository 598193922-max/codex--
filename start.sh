#!/bin/bash
# 清除Python缓存
echo "清除Python缓存..."
rm -rf __pycache__
find . -type f -name "*.pyc" -not -path "./python/*" -delete 2>/dev/null
find . -type f -name "*.pyo" -not -path "./python/*" -delete 2>/dev/null
find . -type d -name "__pycache__" -not -path "./python/*" -exec rm -rf {} + 2>/dev/null

echo "启动服务器..."
python main.py
