# Auto Video Editor - API Documentation

## Overview
The Auto Video Editor API provides a comprehensive interface for uploading, processing, and managing videos. All endpoints follow REST principles and return JSON responses.

## Base URL
```
http://localhost:3000/api (for development)
https://your-domain.com/api (for production)
```

## Common Response Format

### Success Response
```json
{
  "status": "success",
  "data": { ... }
}
```

### Error Response
```json
{
  "status": "error",
  "error": "Error message",
  "details": "Additional error details (optional)"
}
```

## Authentication
Most endpoints require authentication. Include the JWT token in the Authorization header:

```
Authorization: Bearer <jwt_token>
```

## Endpoints

### Health Check
#### GET `/health`
Check the health status of the API.

**Response:**
```json
{
  "status": "OK",
  "message": "Auto Video Editor API is running",
  "timestamp": "2026-01-30T10:00:00.000Z"
}
```

### Video Management

#### GET `/videos`
Retrieve a list of all uploaded videos.

**Query Parameters:**
- `limit` (optional): Number of videos to return
- `offset` (optional): Number of videos to skip

**Response:**
```json
[
  {
    "id": "uuid-string",
    "originalName": "original-filename.mp4",
    "fileName": "stored-filename.mp4",
    "filePath": "path/to/stored/file.mp4",
    "size": 12345678,
    "format": "mp4",
    "status": "uploaded|processing|completed|failed",
    "createdAt": "2026-01-30T10:00:00.000Z",
    "updatedAt": "2026-01-30T10:00:00.000Z",
    "duration": 120.5,
    "resolution": "1920x1080",
    "bitrate": 2000
  }
]
```

#### POST `/videos/upload`
Upload a video file.

**Request:**
- Form data with field name `video`
- Supported formats: MP4, MOV, AVI, MKV, WMV, FLV, WEBM
- Maximum file size: 500MB (configurable)

**Response:**
```json
{
  "id": "uuid-string",
  "originalName": "original-filename.mp4",
  "fileName": "stored-filename.mp4",
  "filePath": "path/to/stored/file.mp4",
  "size": 12345678,
  "format": "mp4",
  "status": "uploaded",
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z"
}
```

#### GET `/videos/:id`
Retrieve details of a specific video.

**Parameters:**
- `id`: Video ID

**Response:**
```json
{
  "id": "uuid-string",
  "originalName": "original-filename.mp4",
  "fileName": "stored-filename.mp4",
  "filePath": "path/to/stored/file.mp4",
  "size": 12345678,
  "format": "mp4",
  "status": "uploaded",
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z",
  "duration": 120.5,
  "resolution": "1920x1080",
  "bitrate": 2000
}
```

#### POST `/videos/:id/process`
Process a video with specified parameters.

**Parameters:**
- `id`: Video ID

**Query Parameters:**
- `startTime` (optional): Start time for clipping (HH:MM:SS format)
- `endTime` (optional): End time for clipping (HH:MM:SS format)
- `resolution` (optional): Output resolution (480p, 720p, 1080p, 4k)
- `bitrate` (optional): Output bitrate (e.g., "2M", "1000k")
- `muteAudio` (optional): Mute audio track ("true" or "false")
- `speed` (optional): Playback speed multiplier (0.1x to 10x)
- `aspectRatio` (optional): Output aspect ratio (e.g., "16:9", "4:3")

**Response:**
```json
{
  "id": "uuid-string",
  "originalName": "original-filename.mp4",
  "fileName": "processed-filename.mp4",
  "filePath": "path/to/processed/file.mp4",
  "size": 12345678,
  "format": "mp4",
  "status": "completed",
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z"
}
```

#### GET `/videos/:id/metadata`
Extract metadata from a video file.

**Parameters:**
- `id`: Video ID

**Response:**
```json
{
  "videoId": "uuid-string",
  "metadata": {
    "duration": 120.5,
    "format": "mov,mp4,m4a,3gp,3g2,mj2",
    "resolution": "1920x1080",
    "fps": 30,
    "bitrate": 2000
  }
}
```

### Job Management

#### GET `/jobs`
Retrieve a list of all processing jobs.

**Query Parameters:**
- `status` (optional): Filter by status (queued, processing, completed, failed)
- `videoId` (optional): Filter by video ID
- `limit` (optional): Number of jobs to return
- `offset` (optional): Number of jobs to skip

**Response:**
```json
[
  {
    "id": "uuid-string",
    "videoId": "uuid-string",
    "status": "queued|processing|completed|failed",
    "progress": 75,
    "params": {
      "startTime": "00:00:10",
      "endTime": "00:00:30",
      "resolution": "720p",
      "bitrate": "2M",
      "muteAudio": false,
      "speed": 1.5
    },
    "createdAt": "2026-01-30T10:00:00.000Z",
    "updatedAt": "2026-01-30T10:00:00.000Z",
    "startedAt": "2026-01-30T10:00:00.000Z",
    "completedAt": "2026-01-30T10:00:00.000Z"
  }
]
```

#### GET `/jobs/:id`
Retrieve details of a specific job.

**Parameters:**
- `id`: Job ID

**Response:**
```json
{
  "id": "uuid-string",
  "videoId": "uuid-string",
  "status": "processing",
  "progress": 45,
  "params": {
    "startTime": "00:00:10",
    "endTime": "00:00:30",
    "resolution": "720p",
    "bitrate": "2M",
    "muteAudio": false,
    "speed": 1.5
  },
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z",
  "startedAt": "2026-01-30T10:00:00.000Z",
  "completedAt": null
}
```

#### POST `/jobs`
Create a new processing job.

**Request Body:**
```json
{
  "videoId": "uuid-string",
  "params": {
    "startTime": "00:00:10",
    "endTime": "00:00:30",
    "resolution": "720p",
    "bitrate": "2M",
    "muteAudio": false,
    "speed": 1.5,
    "aspectRatio": "16:9"
  }
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "videoId": "uuid-string",
  "status": "queued",
  "progress": 0,
  "params": {
    "startTime": "00:00:10",
    "endTime": "00:00:30",
    "resolution": "720p",
    "bitrate": "2M",
    "muteAudio": false,
    "speed": 1.5,
    "aspectRatio": "16:9"
  },
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z"
}
```

### Template Management

#### GET `/templates`
Retrieve a list of all available templates.

**Query Parameters:**
- `name` (optional): Filter by template name
- `limit` (optional): Number of templates to return
- `offset` (optional): Number of templates to skip

**Response:**
```json
[
  {
    "id": "uuid-string",
    "name": "Instagram Story",
    "description": "Optimized for Instagram Stories (9:16 aspect ratio)",
    "params": {
      "resolution": "1080x1920",
      "aspectRatio": "9:16",
      "bitrate": "5M"
    },
    "isDefault": true,
    "createdAt": "2026-01-30T10:00:00.000Z",
    "updatedAt": "2026-01-30T10:00:00.000Z"
  }
]
```

#### POST `/templates`
Create a new template.

**Request Body:**
```json
{
  "name": "My Custom Template",
  "description": "A custom processing template",
  "params": {
    "resolution": "720p",
    "bitrate": "2M",
    "speed": 1.5
  }
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "name": "My Custom Template",
  "description": "A custom processing template",
  "params": {
    "resolution": "720p",
    "bitrate": "2M",
    "speed": 1.5
  },
  "isDefault": false,
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z"
}
```

#### POST `/templates/:id/apply/:videoId`
Apply a template to a video.

**Parameters:**
- `id`: Template ID
- `videoId`: Video ID

**Response:**
```json
{
  "id": "uuid-string",
  "videoId": "uuid-string",
  "status": "queued",
  "progress": 0,
  "params": {
    "resolution": "720p",
    "bitrate": "2M",
    "speed": 1.5
  },
  "createdAt": "2026-01-30T10:00:00.000Z",
  "updatedAt": "2026-01-30T10:00:00.000Z"
}
```

### User Management

#### POST `/auth/register`
Register a new user.

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "username": "john_doe",
  "email": "john@example.com",
  "role": "user",
  "createdAt": "2026-01-30T10:00:00.000Z",
  "token": "jwt_token_here"
}
```

#### POST `/auth/login`
Authenticate a user.

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "user": {
    "id": "uuid-string",
    "username": "john_doe",
    "email": "john@example.com",
    "role": "user"
  },
  "token": "jwt_token_here"
}
```

## Error Codes

| Code | Description |
|------|-------------|
| 400 | Bad Request - Invalid input parameters |
| 401 | Unauthorized - Missing or invalid authentication |
| 403 | Forbidden - Insufficient permissions |
| 404 | Not Found - Requested resource does not exist |
| 409 | Conflict - Resource already exists |
| 413 | Payload Too Large - File exceeds size limit |
| 429 | Too Many Requests - Rate limit exceeded |
| 500 | Internal Server Error - Unexpected server error |

## Processing Parameters Guide

### Resolution Options
- `480p` - Standard definition (854x480)
- `720p` - HD (1280x720)
- `1080p` - Full HD (1920x1080)
- `4k` - Ultra HD (3840x2160)
- Custom - Specify as WIDTHxHEIGHT (e.g., "1280x720")

### Bitrate Guidelines
- Low quality: 1M (1000k)
- Medium quality: 2M (2000k)
- High quality: 5M (5000k)
- Very high quality: 10M (10000k)

### Speed Options
- Slow motion: 0.1x to 0.9x
- Normal: 1.0x
- Fast forward: 1.1x to 10x

### Aspect Ratio Options
- `16:9` - Widescreen (most common)
- `4:3` - Standard screen
- `1:1` - Square (social media)
- `9:16` - Vertical (stories)