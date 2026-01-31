#!/bin/bash

# 自动视频编辑系统启动脚本

echo "🚀 Starting Auto Video Editor Service..."
echo "=========================================="

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed"
    exit 1
fi

# 检查虚拟环境
if [ -d "venv" ]; then
    echo "🔌 Activating virtual environment..."
    source venv/bin/activate
else
    echo "⚠️  Warning: No virtual environment found. Consider creating one with 'python -m venv venv'"
fi

# 检查依赖
echo "📦 Checking dependencies..."
if [ -f "requirements.txt" ]; then
    pip list --format=freeze | grep -f requirements.txt > /dev/null || {
        echo "📦 Installing/Updating dependencies..."
        pip install -r requirements.txt
    }
else
    echo "⚠️  requirements.txt not found"
fi

# 创建必要目录
echo "📁 Creating necessary directories..."
mkdir -p uploads outputs temp

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found. Using defaults."
    echo "📋 Please copy .env.example to .env and configure your API keys"
else
    echo "🔐 Loading environment variables..."
    export $(cat .env | xargs)
fi

# 启动服务
echo "🎬 Starting video editor service on port 5001..."
echo "💡 Access the service at: http://localhost:5001"
echo "🔧 API endpoints:"
echo "   - GET / : Service info"
echo "   - POST /upload : Upload video"
echo "   - POST /edit-enhanced : Enhanced editing"
echo "   - POST /analyze : Video analysis"
echo "   - GET /health : Health check"
echo "   - GET /stats : System stats"
echo ""
echo "📝 Press Ctrl+C to stop the service"

python app.py