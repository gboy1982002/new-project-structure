#!/bin/bash

# Auto Video Editor Deployment Script

set -e  # Exit on any error

echo "🚀 Starting Auto Video Editor deployment..."

# Check if Docker is installed
if ! [ -x "$(command -v docker)" ]; then
  echo "❌ Docker is not installed. Please install Docker first."
  exit 1
fi

# Check if Docker Compose is installed
if ! [ -x "$(command -v docker-compose)" ]; then
  echo "❌ Docker Compose is not installed. Please install Docker Compose first."
  exit 1
fi

# Navigate to project directory
cd ~/projects/auto-video-editor

echo "📁 Project directory: $(pwd)"

# Pull latest changes (if this is a git repository)
if [ -d .git ]; then
  echo "🔄 Pulling latest changes..."
  git pull origin main
fi

# Build and start services
echo "🔨 Building and starting services..."
docker-compose down
docker-compose build
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "✅ Checking service status..."
docker-compose ps

echo ""
echo "🎉 Auto Video Editor has been successfully deployed!"
echo ""
echo "🌐 Access the application at:"
echo "   Frontend: http://localhost:3001"
echo "   Backend API: http://localhost:3000"
echo "   API Docs: http://localhost:3000/api"
echo ""
echo "🔧 To view logs: docker-compose logs -f"
echo "📦 To stop services: docker-compose down"
echo ""

# Show final status
docker-compose ps