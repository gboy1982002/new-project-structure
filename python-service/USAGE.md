# Auto Video Editor - Usage Guide

## Overview
This document explains how to use the Auto Video Editor tool for downloading and processing YouTube videos.

## Prerequisites

### System Requirements
- Docker installed on your system
- At least 2GB free disk space for processing
- Stable internet connection for downloads

### Installation Requirements
Before using this tool, you need to install:
- `yt-dlp` - for downloading videos from YouTube
- `ffmpeg` - for video processing (already included in Docker container)

## Installation

### Installing Dependencies
```bash
# Install yt-dlp (requires Python)
pip install yt-dlp

# Install ffmpeg (Ubuntu/Debian)
sudo apt-get install ffmpeg

# Install ffmpeg (macOS)
brew install ffmpeg
```

## Quick Start

### 1. Build and Run the Service
```bash
# Navigate to the project directory
cd ~/projects/auto-video-editor

# Build the Docker image
docker build -t auto-video-editor .

# Run the service
docker run -d --name auto-video-editor -p 3000:3000 auto-video-editor

# Verify the service is running
curl http://localhost:3000/health
```

### 2. Download a YouTube Video
```bash
# Download a video (replace with your desired URL)
yt-dlp -f 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4][height<=720]' \
       -o "downloaded_video.%(ext)s" \
       "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

### 3. Upload and Process the Video
```bash
# Upload video to the processing service
curl -X POST \
  -F "video=@downloaded_video.mp4" \
  http://localhost:3000/api/upload

# Process the video (using the returned fileId)
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "videoId": "returned_file_id_from_upload",
    "template": "short_form_v1",
    "duration": 30,
    "aspectRatio": "9:16"
  }' \
  http://localhost:3000/api/process
```

## Complete Workflow Example

Here's a complete example of downloading a YouTube video and processing it:

```bash
#!/bin/bash

# Download a video from YouTube
VIDEO_URL="https://www.youtube.com/watch?v=0qR3hlf-gW0"  # Example: NASA video
yt-dlp -f 'bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[ext=mp4][height<=720]' \
       -o "input_video.%(ext)s" \
       --restrict-filenames \
       "$VIDEO_URL"

# Get the downloaded filename
INPUT_FILE=$(ls input_video.*.mp4 | head -n 1)

# Upload to our service
UPLOAD_RESPONSE=$(curl -s -X POST \
  -F "video=@$INPUT_FILE" \
  http://localhost:3000/api/upload)

FILE_ID=$(echo $UPLOAD_RESPONSE | jq -r '.fileId')

# Process the video
PROCESS_RESPONSE=$(curl -s -X POST \
  -H "Content-Type: application/json" \
  -d "{\"videoId\": \"$FILE_ID\", \"duration\": 15}" \
  http://localhost:3000/api/process)

JOB_ID=$(echo $PROCESS_RESPONSE | jq -r '.jobId')

echo "Processing started with job ID: $JOB_ID"

# Check status
while true; do
  STATUS=$(curl -s http://localhost:3000/api/status/$JOB_ID)
  CURRENT_STATUS=$(echo $STATUS | jq -r '.status')
  PROGRESS=$(echo $STATUS | jq -r '.progress')
  
  echo "Status: $CURRENT_STATUS, Progress: $PROGRESS%"
  
  if [ "$CURRENT_STATUS" = "completed" ]; then
    break
  elif [ "$CURRENT_STATUS" = "failed" ]; then
    echo "Processing failed"
    exit 1
  fi
  
  sleep 5
done

echo "Processing completed!"
```

## API Endpoints

### Health Check
```
GET /health
```

### Upload Single Video
```
POST /api/upload
Content-Type: multipart/form-data
Body: video (file)
```

### Upload Multiple Videos (Batch)
```
POST /api/upload/batch
Content-Type: multipart/form-data
Body: videos[] (multiple files, up to 10)
```

### Process Single Video
```
POST /api/process
Content-Type: application/json
Body: {
  "videoId": "uploaded_file_id",
  "template": "template_name",
  "duration": 30,
  "aspectRatio": "9:16",
  "startTime": "00:00:00",        // Optional: start time for clipping (HH:MM:SS)
  "endTime": "00:00:30",          // Optional: end time for clipping (HH:MM:SS)
  "resolution": "1080p",          // Optional: output resolution (e.g., 480p, 720p, 1080p)
  "bitrate": "2M",                // Optional: output bitrate (e.g., 1M, 2M, 4M)
  "muteAudio": false,             // Optional: mute audio track
  "speed": 1.0                    // Optional: playback speed multiplier
}
```

### Process Multiple Videos (Batch)
```
POST /api/process/batch
Content-Type: application/json
Body: {
  "videos": ["video_id_1", "video_id_2", "..."],  // Required: array of video IDs from upload
  "template": "template_name",                     // Optional: processing template
  "duration": 30,                                  // Optional: target duration in seconds
  "aspectRatio": "9:16",                          // Optional: target aspect ratio
  "startTime": "00:00:00",                        // Optional: start time for clipping (HH:MM:SS)
  "endTime": "00:00:30",                          // Optional: end time for clipping (HH:MM:SS)
  "resolution": "1080p",                          // Optional: output resolution
  "bitrate": "2M",                                // Optional: output bitrate
  "muteAudio": false,                             // Optional: mute audio track
  "speed": 1.0                                    // Optional: playback speed multiplier
}
```

### Check Single Job Status
```
GET /api/status/:jobId
```

### Check Batch Job Status
```
GET /api/status/batch/:batchJobId
```

### Get Available Templates
```
GET /api/templates
```

### Apply Template to Video
```
POST /api/templates/apply
Content-Type: application/json
Body: {
  "templateId": "string",    // Required: ID of the template to apply
  "videoId": "string"        // Required: ID of the video (for reference)
}
```

## Docker Container Management

### Starting the Service
```bash
docker run -d --name auto-video-editor -p 3000:3000 auto-video-editor
```

### Stopping the Service
```bash
docker stop auto-video-editor
```

### Viewing Logs
```bash
docker logs auto-video-editor
```

### Removing Container
```bash
docker rm auto-video-editor
```

## Troubleshooting

### Common Issues

1. **Port Already Allocated**
   - Error: `Bind for 0.0.0.0:3000 failed: port is already allocated`
   - Solution: Use a different port: `docker run -p 3001:3000 ...`

2. **Service Not Responding**
   - Check if the container is running: `docker ps`
   - View logs: `docker logs auto-video-editor`
   - Verify the service: `curl http://localhost:3000/health`

3. **Insufficient Disk Space**
   - Free up space in the temp directory: `rm -rf ./temp/*`
   - Monitor disk usage: `df -h`

## Next Steps

1. Enhance the processing capabilities with more video editing features
2. Add database support for job persistence
3. Implement user authentication
4. Add cloud storage integration for large files
5. Create a simple web interface for easier use

## Notes

- The current implementation simulates the video processing for demonstration
- Actual video processing with FFmpeg integration will be added in future versions
- For production use, consider implementing a proper job queue system