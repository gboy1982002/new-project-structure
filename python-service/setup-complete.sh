#!/bin/bash

# Auto Video Editor - Complete Setup Script

echo "🚀 Starting Auto Video Editor setup..."

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p uploads temp
chmod 755 uploads temp

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is not installed. Please install FFmpeg before proceeding."
    echo "Installation instructions:"
    echo "  Ubuntu/Debian: sudo apt update && sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    echo "  CentOS/RHEL: sudo yum install ffmpeg"
    exit 1
else
    echo "✅ FFmpeg is installed: $(ffmpeg -version | head -n1)"
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js v18 or higher."
    exit 1
else
    NODE_VERSION=$(node -v | sed 's/v//')
    if (( $(echo "$NODE_VERSION < 18" | bc -l) )); then
        echo "❌ Node.js version $NODE_VERSION is too old. Please upgrade to v18 or higher."
        exit 1
    else
        echo "✅ Node.js is installed: $(node -v)"
    fi
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed."
    exit 1
else
    echo "✅ npm is installed: $(npm -v)"
fi

# Navigate to backend and install dependencies
echo "🔧 Setting up backend..."
cd backend

# Install backend dependencies
npm install

# Check if .env file exists, create if not
if [ ! -f .env ]; then
    echo "📄 Creating backend .env file..."
    cat > .env << EOF
NODE_ENV=development
PORT=3000
DB_HOST=localhost
DB_PORT=5432
DB_USERNAME=postgres
DB_PASSWORD=postgres
DB_NAME=auto_video_editor
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production
JWT_EXPIRES_IN=1d
MAX_FILE_SIZE=524288000
UPLOAD_PATH=./uploads
FFMPEG_PATH=/usr/bin/ffmpeg
FFPROBE_PATH=/usr/bin/ffprobe
EOF
    echo "✅ Backend .env file created"
else
    echo "✅ Backend .env file already exists"
fi

# Navigate to frontend and install dependencies
echo "🔧 Setting up frontend..."
cd ../frontend

# Install frontend dependencies
npm install

# Check if .env.local file exists, create if not
if [ ! -f .env.local ]; then
    echo "📄 Creating frontend .env.local file..."
    cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:3000/api
EOF
    echo "✅ Frontend .env.local file created"
else
    echo "✅ Frontend .env.local file already exists"
fi

# Return to project root
cd ..

# Build the backend
echo "🔨 Building backend..."
cd backend
npm run build 2>/dev/null || echo "⚠️  Build command not found, skipping build step"

# Test FFmpeg functionality
echo "🧪 Testing FFmpeg functionality..."
cd ..
OUTPUT_FILE="test_output_$(date +%s).mp4"
ffmpeg -f lavfi -i testsrc=size=640x480:rate=1 -vf hue=s=0 -c:v libx264 -preset ultrafast -tune zerolatency -pix_fmt yuv420p -t 2 -y "$OUTPUT_FILE" >/dev/null 2>&1

if [ $? -eq 0 ] && [ -f "$OUTPUT_FILE" ]; then
    echo "✅ FFmpeg is working correctly"
    rm "$OUTPUT_FILE"  # Clean up test file
else
    echo "❌ FFmpeg test failed"
    exit 1
fi

echo "✅ Setup completed successfully!"
echo ""
echo "📋 Next Steps:"
echo "1. Make sure PostgreSQL is running"
echo "2. Update backend/.env with your database credentials if needed"
echo "3. To start the application:"
echo "   - Backend: cd backend && npm run start:dev"
echo "   - Frontend: cd frontend && npm run dev"
echo "4. Or use Docker Compose: docker-compose up --build"
echo ""
echo "🌐 Access the application:"
echo "   - Backend API: http://localhost:3000"
echo "   - Swagger Docs: http://localhost:3000/api"
echo "   - Frontend: http://localhost:3001"
echo ""
echo "📖 Documentation:"
echo "   - API Documentation: API_DOCUMENTATION.md"
echo "   - Functional Description: FUNCTIONAL_DESCRIPTION.md"
echo "   - Error Handling & Security: ERROR_HANDLING_SECURITY.md"