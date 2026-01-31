/**
 * Auto Video Editor - API Server
 * Main entry point for the automated video editing service
 */

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const multer = require('multer');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const config = require('config');

// Initialize app
const app = express();
const PORT = config.get('server.port') || 3000;
const HOST = config.get('server.host') || 'localhost';

// Security middleware
app.use(helmet());

// Enable CORS for all routes
app.use(cors());

// Parse JSON bodies
app.use(express.json({ limit: '10mb' }));

// Configure multer for file uploads
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    const tempDir = config.get('storage.tempDir') || './temp';
    cb(null, tempDir);
  },
  filename: function (req, file, cb) {
    // Generate unique filename
    const uniqueName = `${Date.now()}-${uuidv4()}${path.extname(file.originalname)}`;
    cb(null, uniqueName);
  }
});

const upload = multer({ 
  storage: storage,
  limits: {
    fileSize: config.get('storage.maxFileSize') || '500MB'
  },
  fileFilter: (req, file, cb) => {
    // Accept video files based on file extension
    const allowedExtensions = /mp4|mov|avi|mkv|wmv|flv|webm|m4v|3gp|f4v|swf|mpg|mpeg|mov|avi|ts|mts|m2ts|vob|asf|asx|mng|qt|yuv|rm|rmvb|wmv|mp4|mp4v|mpeg4|webm|mkv|flv|f4v|ogv|avi|mov|qt|wmv|asf|mpg|mpeg|mpe|m2v|mpv|m4e|svi|3gp|3g2|mj2|m4v|f4v|roq|nsv|yuv|gifv|avchd|hevc|h264/i;
    const allowedMimes = /^video\//;  // Allow any video mime type
    
    const extname = allowedExtensions.test(path.extname(file.originalname));
    const mimetype = allowedMimes.test(file.mimetype);

    // Accept if extension is valid (mimetype can be unreliable when uploading)
    if (extname) {
      return cb(null, true);
    } else {
      cb(new Error('Only video files are allowed'));
    }
  }
});

// In-memory job tracking (would use DB in production)
let processingJobs = {};

// In-memory batch job tracking
let batchJobs = {};

// Predefined templates
const TEMPLATES = {
  'tiktok': {
    name: 'TikTok',
    aspectRatio: '9:16',
    resolution: '1080p',
    duration: 60,
    description: 'Vertical video optimized for TikTok (9:16 aspect ratio)'
  },
  'instagram-story': {
    name: 'Instagram Story',
    aspectRatio: '9:16',
    resolution: '1080p',
    duration: 15,
    description: 'Vertical video for Instagram Stories (9:16 aspect ratio)'
  },
  'instagram-post': {
    name: 'Instagram Post',
    aspectRatio: '1:1',
    resolution: '1080p',
    duration: 60,
    description: 'Square video for Instagram Posts (1:1 aspect ratio)'
  },
  'youtube-short': {
    name: 'YouTube Short',
    aspectRatio: '9:16',
    resolution: '1080p',
    duration: 60,
    description: 'Vertical video for YouTube Shorts (9:16 aspect ratio)'
  },
  'landscape': {
    name: 'Landscape Video',
    aspectRatio: '16:9',
    resolution: '1080p',
    duration: 180,
    description: 'Traditional landscape video (16:9 aspect ratio)'
  },
  'short_form_v1': {
    name: 'Short Form Content',
    aspectRatio: '9:16',
    resolution: '720p',
    duration: 30,
    description: 'General short form content template'
  }
};

// Routes
app.get('/', (req, res) => {
  res.json({
    message: 'Auto Video Editor API',
    version: '0.1.0',
    endpoints: {
      upload: 'POST /api/upload',
      process: 'POST /api/process',
      status: 'GET /api/status/:jobId',
      health: 'GET /health'
    }
  });
});

// Health check endpoint
app.get('/health', (req, res) => {
  res.status(200).json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    uptime: process.uptime()
  });
});

// Upload single video endpoint
app.post('/api/upload', upload.single('video'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({
      error: 'No video file uploaded'
    });
  }

  res.json({
    success: true,
    fileId: req.file.filename,
    originalName: req.file.originalname,
    size: req.file.size,
    uploadPath: req.file.path
  });
});

// Upload multiple videos endpoint
app.post('/api/upload/batch', upload.array('videos', 10), (req, res) => {  // Max 10 files
  if (!req.files || req.files.length === 0) {
    return res.status(400).json({
      error: 'No video files uploaded'
    });
  }

  const uploadedFiles = req.files.map(file => ({
    fileId: file.filename,
    originalName: file.originalname,
    size: file.size,
    uploadPath: file.path
  }));

  res.json({
    success: true,
    uploadedCount: uploadedFiles.length,
    files: uploadedFiles
  });
});

// Process video endpoint
app.post('/api/process', (req, res) => {
  const { 
    videoId, 
    template, 
    duration, 
    aspectRatio,
    startTime,
    endTime,
    resolution,
    bitrate,
    muteAudio,
    speed
  } = req.body;

  if (!videoId) {
    return res.status(400).json({
      error: 'videoId is required'
    });
  }

  // Generate a unique job ID
  const jobId = uuidv4();

  // Create job object
  const job = {
    id: jobId,
    videoId,
    template: template || config.get('processing.defaultTemplate'),
    duration,
    aspectRatio,
    startTime,      // New: start time for clipping
    endTime,        // New: end time for clipping
    resolution,     // New: output resolution
    bitrate,        // New: output bitrate
    muteAudio,      // New: whether to mute audio
    speed,          // New: playback speed
    status: 'queued',
    progress: 0,
    createdAt: new Date().toISOString(),
    startedAt: null,
    completedAt: null
  };

  // Store job
  processingJobs[jobId] = job;

  // In a real implementation, we would start the processing here
  // For now, we'll simulate processing in the background
  simulateProcessing(jobId);

  res.json({
    success: true,
    jobId,
    message: 'Video processing started'
  });
});

// Get job status
app.get('/api/status/:jobId', (req, res) => {
  const jobId = req.params.jobId;
  const job = processingJobs[jobId];

  if (!job) {
    return res.status(404).json({
      error: 'Job not found'
    });
  }

  // Prepare response with detailed processing information
  const response = {
    jobId: job.id,
    status: job.status,
    progress: job.progress,
    createdAt: job.createdAt,
    startedAt: job.startedAt,
    completedAt: job.completedAt,
    resultUrl: job.resultUrl,
    details: {
      videoId: job.videoId,
      template: job.template,
      duration: job.duration,
      aspectRatio: job.aspectRatio,
      startTime: job.startTime,
      endTime: job.endTime,
      resolution: job.resolution,
      bitrate: job.bitrate,
      muteAudio: job.muteAudio,
      speed: job.speed
    }
  };

  res.json(response);
});

// Simulate processing (placeholder for actual video processing logic)
function simulateProcessing(jobId) {
  const job = processingJobs[jobId];
  if (!job) return;

  job.status = 'processing';
  job.startedAt = new Date().toISOString();

  // Define processing steps with more granularity
  const steps = [
    {name: 'validation', weight: 5},
    {name: 'analysis', weight: 15}, 
    {name: 'format-conversion', weight: 25},
    {name: 'clipping', weight: 35},  // If startTime/endTime provided
    {name: 'resolution-adjustment', weight: 45},  // If resolution provided
    {name: 'bitrate-control', weight: 55},  // If bitrate provided
    {name: 'audio-processing', weight: 65},  // If muteAudio or speed provided
    {name: 'effects', weight: 75},
    {name: 'rendering', weight: 85},
    {name: 'optimization', weight: 95}
  ];
  
  let stepIndex = 0;

  const interval = setInterval(() => {
    if (stepIndex < steps.length) {
      const step = steps[stepIndex];
      job.progress = step.weight;
      
      // Log specific processing details based on parameters
      let details = '';
      if (job.startTime || job.endTime) {
        details += ` (clipping: ${job.startTime || '0'}-${job.endTime || 'end'})`;
      }
      if (job.resolution) {
        details += ` (resolution: ${job.resolution})`;
      }
      if (job.bitrate) {
        details += ` (bitrate: ${job.bitrate})`;
      }
      if (job.muteAudio) {
        details += ` (mute: ${job.muteAudio})`;
      }
      if (job.speed) {
        details += ` (speed: ${job.speed}x)`;
      }
      
      console.log(`Job ${jobId}: ${step.name} step completed${details}`);
      stepIndex++;
    } else {
      // Complete the job
      clearInterval(interval);
      job.status = 'completed';
      job.progress = 100;
      job.completedAt = new Date().toISOString();
      job.resultUrl = `/api/download/${job.videoId}`;
      console.log(`Job ${jobId}: Completed`);
      
      // If this job is part of a batch, update batch progress
      if (job.batchId) {
        const batchJob = batchJobs[job.batchId];
        if (batchJob) {
          // Check if all jobs in the batch are done
          const allCompleted = batchJob.individualJobs.every(indJobId => {
            const indJob = processingJobs[indJobId];
            return indJob && (indJob.status === 'completed' || indJob.status === 'failed');
          });
          
          if (allCompleted) {
            batchJob.status = 'completed';
            batchJob.completedAt = new Date().toISOString();
            console.log(`Batch ${job.batchId}: All jobs completed`);
          }
        }
      }
    }
  }, 1500); // Reduced interval for faster simulation
}

// Monitor batch progress
function monitorBatchProgress(batchJobId) {
  const batchJob = batchJobs[batchJobId];
  if (!batchJob) return;

  // Check progress every 2 seconds
  const interval = setInterval(() => {
    // Calculate overall progress
    const completedJobs = batchJob.individualJobs.filter(jobId => {
      const job = processingJobs[jobId];
      return job && job.status === 'completed';
    }).length;
    
    const failedJobs = batchJob.individualJobs.filter(jobId => {
      const job = processingJobs[jobId];
      return job && job.status === 'failed';
    }).length;

    const progress = Math.round((completedJobs / batchJob.totalVideos) * 100);
    
    // Update batch job progress
    batchJob.progress = progress;
    batchJob.processedVideos = completedJobs;
    batchJob.failedVideos = failedJobs;
    
    // Determine overall status
    if (completedJobs + failedJobs === batchJob.totalVideos) {
      clearInterval(interval);
      batchJob.completedAt = new Date().toISOString();
      
      if (failedJobs > 0 && completedJobs > 0) {
        batchJob.status = 'partial-completion';
      } else if (failedJobs === batchJob.totalVideos) {
        batchJob.status = 'failed';
      } else if (failedJobs === 0 && completedJobs === batchJob.totalVideos) {
        batchJob.status = 'completed';
      }
      
      console.log(`Batch ${batchJobId}: Overall status ${batchJob.status}, ${completedJobs}/${batchJob.totalVideos} completed`);
    } else {
      console.log(`Batch ${batchJobId}: Progress ${progress}% (${completedJobs}/${batchJob.totalVideos} completed)`);
    }
  }, 2000);
}

// Batch process multiple videos
app.post('/api/process/batch', (req, res) => {
  const { videos, template, duration, aspectRatio, startTime, endTime, resolution, bitrate, muteAudio, speed } = req.body;

  if (!videos || !Array.isArray(videos) || videos.length === 0) {
    return res.status(400).json({
      error: 'videos array is required'
    });
  }

  // Generate a unique batch job ID
  const batchJobId = uuidv4();

  // Create batch job object
  const batchJob = {
    id: batchJobId,
    totalVideos: videos.length,
    processedVideos: 0,
    failedVideos: 0,
    status: 'queued',
    progress: 0,
    createdAt: new Date().toISOString(),
    startedAt: null,
    completedAt: null,
    individualJobs: []
  };

  // Store batch job
  batchJobs[batchJobId] = batchJob;

  // Create individual jobs for each video
  videos.forEach((videoId, index) => {
    const jobId = uuidv4();
    
    const job = {
      id: jobId,
      videoId,
      template: template || config.get('processing.defaultTemplate'),
      duration,
      aspectRatio,
      startTime,
      endTime,
      resolution,
      bitrate,
      muteAudio,
      speed,
      status: 'queued',
      progress: 0,
      createdAt: new Date().toISOString(),
      startedAt: null,
      completedAt: null,
      batchId: batchJobId,  // Link to batch job
      index: index  // Position in batch
    };

    // Store individual job
    processingJobs[jobId] = job;
    
    // Add to batch job tracking
    batchJob.individualJobs.push(jobId);
    
    // Simulate processing for each individual job
    simulateProcessing(jobId);
  });

  // Update batch job status
  batchJob.status = 'processing';
  batchJob.startedAt = new Date().toISOString();

  // Simulate batch progress monitoring
  monitorBatchProgress(batchJobId);

  res.json({
    success: true,
    batchJobId,
    totalVideos: videos.length,
    message: 'Batch processing started'
  });
});

// Get batch job status
app.get('/api/status/batch/:batchJobId', (req, res) => {
  const batchJobId = req.params.batchJobId;
  const batchJob = batchJobs[batchJobId];

  if (!batchJob) {
    return res.status(404).json({
      error: 'Batch job not found'
    });
  }

  // Calculate overall progress
  const completedJobs = batchJob.individualJobs.filter(jobId => {
    const job = processingJobs[jobId];
    return job && job.status === 'completed';
  }).length;
  
  const failedJobs = batchJob.individualJobs.filter(jobId => {
    const job = processingJobs[jobId];
    return job && job.status === 'failed';
  }).length;

  batchJob.processedVideos = completedJobs;
  batchJob.failedVideos = failedJobs;
  batchJob.progress = Math.round((completedJobs / batchJob.totalVideos) * 100);
  
  if (completedJobs + failedJobs === batchJob.totalVideos) {
    batchJob.status = 'completed';
    if (failedJobs > 0 && completedJobs > 0) {
      batchJob.status = 'partial-completion';
    } else if (failedJobs === batchJob.totalVideos) {
      batchJob.status = 'failed';
    } else if (failedJobs === 0 && completedJobs === batchJob.totalVideos) {
      batchJob.status = 'completed';
    }
  }

  // Prepare response with detailed information
  const response = {
    batchJobId: batchJob.id,
    status: batchJob.status,
    progress: batchJob.progress,
    totalVideos: batchJob.totalVideos,
    processedVideos: batchJob.processedVideos,
    failedVideos: batchJob.failedVideos,
    createdAt: batchJob.createdAt,
    startedAt: batchJob.startedAt,
    completedAt: batchJob.completedAt,
    individualJobs: batchJob.individualJobs.map(jobId => {
      const job = processingJobs[jobId];
      if (!job) return null;
      return {
        jobId: job.id,
        videoId: job.videoId,
        status: job.status,
        progress: job.progress,
        index: job.index
      };
    }).filter(Boolean)
  };

  res.json(response);
});

// Get available templates
app.get('/api/templates', (req, res) => {
  const templatesList = Object.keys(TEMPLATES).map(key => ({
    id: key,
    name: TEMPLATES[key].name,
    aspectRatio: TEMPLATES[key].aspectRatio,
    resolution: TEMPLATES[key].resolution,
    duration: TEMPLATES[key].duration,
    description: TEMPLATES[key].description
  }));
  
  res.json({
    success: true,
    templates: templatesList,
    count: templatesList.length
  });
});

// Apply template to a video (returns template settings)
app.post('/api/templates/apply', (req, res) => {
  const { templateId, videoId } = req.body;
  
  if (!templateId) {
    return res.status(400).json({
      error: 'templateId is required'
    });
  }
  
  const template = TEMPLATES[templateId];
  if (!template) {
    return res.status(404).json({
      error: 'Template not found'
    });
  }
  
  // Return template settings that can be used for processing
  res.json({
    success: true,
    templateId,
    settings: {
      aspectRatio: template.aspectRatio,
      resolution: template.resolution,
      duration: template.duration
    },
    message: `Template ${template.name} applied successfully`
  });
});

// Placeholder for download endpoint
app.get('/api/download/:videoId', (req, res) => {
  res.status(501).json({
    error: 'Download endpoint not implemented in this example'
  });
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    error: 'Something went wrong!',
    message: err.message
  });
});

// 404 handler
app.use('*', (req, res) => {
  res.status(404).json({
    error: 'Route not found'
  });
});

// Start server
app.listen(PORT, HOST, () => {
  console.log(`Auto Video Editor API server running on http://${HOST}:${PORT}`);
  console.log(`Health check: http://${HOST}:${PORT}/health`);
});

module.exports = app;