const express = require('express');
const multer = require('multer');
const { exec } = require('child_process');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;

// 设置multer用于文件上传
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, 'uploads/');
  },
  filename: (req, file, cb) => {
    cb(null, Date.now() + '-' + file.originalname);
  }
});
const upload = multer({ storage });

// 创建uploads目录
if (!fs.existsSync('uploads')) {
  fs.mkdirSync('uploads');
}

// 健康检查端点
app.get('/health', (req, res) => {
  res.json({ status: 'OK', message: 'Auto Video Editor API is running' });
});

// 获取所有视频端点
app.get('/videos', (req, res) => {
  fs.readdir('uploads', (err, files) => {
    if (err) {
      return res.status(500).json({ error: 'Unable to read uploads directory' });
    }
    
    const videos = files.map(file => {
      const filePath = path.join('uploads', file);
      const stat = fs.statSync(filePath);
      return {
        id: file.split('-')[0],
        originalName: file.substring(file.indexOf('-') + 1),
        fileName: file,
        filePath: filePath,
        size: stat.size,
        format: path.extname(file).substring(1),
        status: 'uploaded',
        createdAt: stat.birthtime,
        updatedAt: stat.mtime
      };
    });
    
    res.json(videos);
  });
});

// 视频上传端点
app.post('/videos/upload', upload.single('video'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No file uploaded' });
  }

  const filePath = req.file.path;
  const stat = fs.statSync(filePath);
  
  const videoInfo = {
    id: req.file.filename.split('-')[0],
    originalName: req.file.originalname,
    fileName: req.file.filename,
    filePath: filePath,
    size: stat.size,
    format: path.extname(req.file.originalname).substring(1),
    status: 'uploaded',
    createdAt: stat.birthtime,
    updatedAt: stat.mtime
  };

  res.status(201).json(videoInfo);
});

// 视频处理端点（简化版）
app.post('/videos/:id/process', (req, res) => {
  const videoId = req.params.id;
  const videos = fs.readdirSync('uploads');
  const videoFile = videos.find(f => f.startsWith(videoId));
  
  if (!videoFile) {
    return res.status(404).json({ error: 'Video not found' });
  }

  // 这里可以实现实际的视频处理逻辑
  // 目前返回模拟响应
  const mockProcessedVideo = {
    id: videoId,
    originalName: videoFile.substring(videoFile.indexOf('-') + 1),
    fileName: videoFile,
    filePath: path.join('uploads', videoFile),
    size: fs.statSync(path.join('uploads', videoFile)).size,
    format: path.extname(videoFile).substring(1),
    status: 'processed',
    createdAt: new Date(),
    updatedAt: new Date()
  };

  res.json(mockProcessedVideo);
});

// 根路径
app.get('/', (req, res) => {
  res.json({ 
    message: 'Welcome to Auto Video Editor API',
    endpoints: {
      'GET /': 'This message',
      'GET /health': 'Health check',
      'GET /videos': 'Get all videos',
      'POST /videos/upload': 'Upload a video',
      'POST /videos/:id/process': 'Process a video'
    }
  });
});

app.listen(PORT, () => {
  console.log(`Auto Video Editor API is running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/health`);
  console.log(`API Base: http://localhost:${PORT}/`);
});