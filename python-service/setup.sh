#!/bin/bash

# Auto Video Editor Setup Script

echo "Setting up Auto Video Editor..."

# 创建必要的目录
echo "Creating directories..."
mkdir -p uploads outputs temp

# 检查Python版本
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "Found Python $python_version"

# 检查是否已安装pip
if ! command -v pip3 &> /dev/null; then
    echo "Installing pip..."
    sudo apt update
    sudo apt install -y python3-pip
fi

# 安装依赖
echo "Installing dependencies..."
pip3 install -r requirements.txt

# 创建环境配置文件（如果不存在）
if [ ! -f ".env" ]; then
    echo "Creating .env file from example..."
    cp .env.example .env
    echo "Please edit .env file to add your API keys"
fi

# 验证安装
echo "Verifying installation..."
python3 -c "
import sys
missing_packages = []

try:
    import cv2
except ImportError:
    missing_packages.append('opencv-python')

try:
    import moviepy
except ImportError:
    missing_packages.append('moviepy')

try:
    import tensorflow
except ImportError:
    missing_packages.append('tensorflow')

try:
    import torch
except ImportError:
    missing_packages.append('torch')

try:
    import flask
except ImportError:
    missing_packages.append('flask')

if missing_packages:
    print('Missing packages:', ', '.join(missing_packages))
else:
    print('All packages installed successfully!')
"

echo "Setup completed!"
echo ""
echo "To start the application, run:"
echo "  python3 app.py"
echo ""
echo "To run tests, run:"
echo "  python3 test_api.py"