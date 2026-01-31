#!/bin/bash

# Auto Video Editor Development Setup Script

set -e  # Exit on any error

echo "🚀 Setting up Auto Video Editor for development..."

# Check if Node.js is installed
if ! [ -x "$(command -v node)" ]; then
  echo "❌ Node.js is not installed. Please install Node.js first."
  exit 1
fi

# Check Node.js version
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
  echo "❌ Node.js version is too old. Please upgrade to Node.js v18 or higher."
  exit 1
fi

# Check if FFmpeg is installed
if ! [ -x "$(command -v ffmpeg)" ]; then
  echo "❌ FFmpeg is not installed. Installing FFmpeg..."
  if command -v apt-get &> /dev/null; then
    sudo apt-get update
    sudo apt-get install -y ffmpeg
  elif command -v yum &> /dev/null; then
    sudo yum install -y ffmpeg
  elif command -v brew &> /dev/null; then
    brew install ffmpeg
  else
    echo "❌ Could not install FFmpeg automatically. Please install it manually."
    exit 1
  fi
fi

echo "✅ Prerequisites check passed."

# Navigate to project directory
PROJECT_DIR="$HOME/projects/auto-video-editor"
cd "$PROJECT_DIR"

echo "📁 Project directory: $(pwd)"

# Setup backend
echo "⚙️  Setting up backend..."
cd backend

# Copy environment example if .env doesn't exist
if [ ! -f .env ]; then
  cp .env.example .env
  echo "📋 Created .env file from example"
fi

# Install dependencies
echo "📦 Installing backend dependencies..."
npm install

# Setup frontend
echo "⚙️  Setting up frontend..."
cd ../frontend

# Copy environment example if .env.local doesn't exist
if [ ! -f .env.local ]; then
  cp .env.example .env.local
  echo "📋 Created .env.local file from example"
fi

# Install dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Go back to project root
cd ..

# Create uploads directory
mkdir -p backend/uploads
echo "📁 Created uploads directory"

echo ""
echo "🎉 Development setup complete!"
echo ""
echo "🛠️  To start development servers:"
echo "   Terminal 1 (Backend): cd backend && npm run start:dev"
echo "   Terminal 2 (Frontend): cd frontend && npm run dev"
echo ""
echo "🌐 Access the application at:"
echo "   Frontend: http://localhost:3000 (by default)"
echo "   Backend API: http://localhost:3000/api (by default)"
echo ""
echo "🧪 To run tests: cd backend && npm run test"
echo "📝 To view API docs: http://localhost:3000/api (when backend is running)"
echo ""