# 自动视频编辑系统 - 使用示例

## 环境设置

### 安装依赖
```bash
pip install -r requirements.txt
```

### 配置API密钥
```bash
cp .env.example .env
# 编辑 .env 文件并添加API密钥
```

### 启动服务
```bash
python app.py
# 或者
bash start.sh
```

## 基础使用示例

### 1. 上传视频
```bash
curl -X POST http://localhost:5001/upload \
  -F "video=@/path/to/your/video.mp4"
```

响应示例：
```json
{
  "message": "Video uploaded successfully",
  "filename": "abc123_video.mp4",
  "filepath": "uploads/abc123_video.mp4"
}
```

### 2. 基础编辑
```bash
curl -X POST http://localhost:5001/edit \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "abc123_video.mp4",
    "options": {
      "brightness": 1.1,
      "contrast": 1.2
    },
    "preferences": {
      "editing_style": "balanced"
    }
  }'
```

## 高级使用示例

### 1. 增强版编辑（多模型AI分析）

#### 使用单个模型
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "abc123_video.mp4",
    "visual_models": ["gpt_vision"],
    "preferences": {
      "editing_style": "cinematic",
      "color_grade": "warm",
      "audio_mixing": {
        "music_volume": 0.7,
        "dialogue_volume": 1.0
      }
    }
  }'
```

#### 使用多个模型
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "abc123_video.mp4",
    "visual_models": ["gpt_vision", "gemini", "qwen"],
    "options": {
      "brightness": 1.1,
      "contrast": 1.2,
      "saturation": 1.1
    },
    "preferences": {
      "editing_style": "dynamic",
      "color_grade": "vibrant",
      "special_effects": ["color_pop", "vignette"]
    }
  }'
```

### 2. 查询任务状态
```bash
curl http://localhost:5001/status/task_abc123
```

响应示例：
```json
{
  "task_id": "task_abc123",
  "status": "completed",
  "progress": 100,
  "result": {
    "output_file": "outputs/enhanced_final_abc123_123456789.mp4",
    "original_duration": 120.5,
    "final_duration": 95.2,
    "enhancement_level": "advanced",
    "multi_model_analysis": {
      "individual_results": {
        "gpt_vision": {...},
        "gemini": {...}
      },
      "synthesized_analysis": "综合分析结果...",
      "recommendations": {...}
    }
  }
}
```

## 配置多API密钥示例

### 环境变量配置
```bash
# .env 文件
OPENAI_API_KEYS=sk-key1,sk-key2,sk-key3,sk-key4,sk-key5
GEMINI_API_KEYS=gemini-key1,gemini-key2,gemini-key3
QWEN_API_KEYS=dashscope-key1,dashscope-key2
MINMAX_API_KEYS=minmax-key1,minmax-key2
KIMI_API_KEYS=kimi-key1,kimi-key2,kimi-key3
ELEVENLABS_API_KEYS=elevenlabs-key1,elevenlabs-key2

# 视频处理配置
SCENE_DETECTION_SENSITIVITY=0.3
HIGHLIGHT_EXTRACTION_METHOD=multi_criteria
VIDEO_STABILIZATION_ENABLED=true

# 服务配置
PORT=5001
MAX_CONCURRENT_TASKS=3
ENHANCED_EDITING_ENABLED=true
```

## Python客户端使用示例

### 基础客户端
```python
import requests
import json
import time

class VideoEditorClient:
    def __init__(self, base_url="http://localhost:5001"):
        self.base_url = base_url
    
    def upload_video(self, file_path):
        """上传视频文件"""
        with open(file_path, 'rb') as f:
            response = requests.post(
                f"{self.base_url}/upload",
                files={'video': f}
            )
        return response.json()
    
    def start_basic_edit(self, filename, options=None, preferences=None):
        """启动基础编辑任务"""
        payload = {
            'input_file': filename,
            'options': options or {},
            'preferences': preferences or {}
        }
        response = requests.post(
            f"{self.base_url}/edit",
            json=payload
        )
        return response.json()
    
    def start_enhanced_edit(self, filename, visual_models=None, options=None, preferences=None):
        """启动增强版编辑任务"""
        payload = {
            'input_file': filename,
            'visual_models': visual_models or ['gpt_vision', 'gemini'],
            'options': options or {},
            'preferences': preferences or {}
        }
        response = requests.post(
            f"{self.base_url}/edit-enhanced",
            json=payload
        )
        return response.json()
    
    def get_task_status(self, task_id):
        """获取任务状态"""
        response = requests.get(f"{self.base_url}/status/{task_id}")
        return response.json()
    
    def download_video(self, filename):
        """下载编辑后的视频"""
        response = requests.get(f"{self.base_url}/download/{filename}")
        return response.content

# 使用示例
client = VideoEditorClient()

# 上传视频
upload_result = client.upload_video("my_video.mp4")
filename = upload_result['filename']

# 启动增强版编辑任务
edit_result = client.start_enhanced_edit(
    filename=filename,
    visual_models=['gpt_vision', 'gemini', 'qwen'],
    preferences={
        'editing_style': 'cinematic',
        'color_grade': 'warm'
    }
)

task_id = edit_result['task_id']
print(f"Started task: {task_id}")

# 轮询任务状态
while True:
    status = client.get_task_status(task_id)
    print(f"Progress: {status['progress']}% - Status: {status['status']}")
    
    if status['status'] in ['completed', 'failed']:
        break
    
    time.sleep(5)  # 每5秒检查一次

if status['status'] == 'completed':
    output_file = status['result']['output_file']
    filename = output_file.split('/')[-1]
    
    # 下载视频
    video_content = client.download_video(filename)
    with open(f"edited_{filename}", 'wb') as f:
        f.write(video_content)
    
    print(f"Video downloaded as edited_{filename}")
```

## API池管理使用示例

### 查看API池状态
```python
from src.core.model_manager import ModelManager

# 初始化模型管理器
model_manager = ModelManager({})

# 查看所有模型的API池状态
pool_status = model_manager.get_pool_status()
print("API Pool Status:")
for model, status in pool_status.items():
    print(f"  {model}: {status['active_keys']}/{status['total_keys']} active, {status['total_remaining_quota']:.1f} quota remaining")

# 查看特定模型的状态
openai_status = model_manager.get_pool_status('openai')
print(f"OpenAI: {openai_status['active_keys']} active keys")
```

## 高级功能示例

### 1. 自定义编辑脚本
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "input_video.mp4",
    "visual_models": ["gpt_vision", "gemini"],
    "preferences": {
      "narrative_structure": {
        "three_act_structure": true,
        "hook_timing": "first_10_percent",
        "climax_placement": "last_20_percent"
      },
      "pacing_and_rhythm": {
        "intro_pacing": "slow_to_moderate",
        "main_content_pacing": "variable_based_on_content"
      },
      "color_grading": {
        "style": "natural_with_enhancement",
        "temperature_adjustment": "slightly_warm",
        "saturation_level": "moderate_enhancement"
      },
      "special_effects": {
        "recommended_effects": ["color_pop", "vignette", "film_grain"],
        "intensity_levels": {
          "color_pop": "moderate",
          "vignette": "subtle",
          "film_grain": "light"
        }
      }
    }
  }'
```

### 2. 平台优化
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "input_video.mp4",
    "visual_models": ["qwen"],
    "preferences": {
      "platform_optimization": {
        "aspect_ratio_by_platform": {
          "tiktok": "9:16",
          "instagram_story": "9:16",
          "youtube": "16:9",
          "instagram_feed": "1:1"
        },
        "bitrate_strategy": "variable_bitrate_high_quality"
      }
    }
  }'
```

## 错误处理

### 常见错误及解决方案

1. **API密钥错误**
   ```json
   {"error": "OpenAI API key not provided"}
   ```
   解决方案：检查.env文件中的API密钥配置

2. **文件格式错误**
   ```json
   {"error": "Unsupported file format: wmv"}
   ```
   解决方案：使用支持的格式（mp4, mov, avi, mkv等）

3. **文件过大**
   ```json
   {"error": "File too large"}
   ```
   解决方案：压缩视频或调整MAX_FILE_SIZE配置

4. **任务超时**
   ```json
   {"status": "failed", "error": "Processing timeout"}
   ```
   解决方案：检查服务器资源或调整超时配置