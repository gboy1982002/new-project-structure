# 自动视频编辑系统 - 功能详解

## 核心功能

### 1. AI驱动的智能编辑
- **多模型支持**: 支持OpenAI GPT-4 Vision、Google Gemini、阿里通义千问、Moonshot Kimi等多个AI模型
- **内容分析**: 深度分析视频内容、场景、人物、对象
- **智能建议**: 基于内容生成专业的编辑建议和风格推荐
- **多模型融合**: 结合多个AI模型的优势，提供更准确的分析结果

### 2. 高级视频处理
- **场景检测**: 高级场景变化检测算法，支持多种检测方法
- **亮点提取**: 基于运动、人脸、亮度变化等多维度提取视频亮点
- **视频稳定**: 自动视频稳定功能，减少抖动
- **色彩校正**: 高级颜色分级和校正功能

### 3. 多样化编辑效果
- **滤镜效果**: Vintage、Cinematic、Black & White等多种滤镜
- **转场效果**: Cut、Fade、Slide等多种转场效果
- **音频处理**: 音频混音、降噪、EQ调节
- **字幕添加**: 支持样式丰富的字幕添加

### 4. API池管理
- **多密钥轮换**: 自动在多个API密钥间轮换，避免单点故障
- **额度管理**: 实时跟踪API使用额度
- **故障转移**: 自动检测并绕过失效的API密钥
- **负载均衡**: 在多个API密钥间均衡请求负载

## API端点

### 基础功能
- `GET /` - 获取API信息和版本
- `POST /upload` - 上传视频文件
- `POST /edit` - 启动基础视频编辑任务
- `POST /edit-enhanced` - 启动增强版视频编辑任务
- `GET /status/<task_id>` - 查询任务状态
- `GET /download/<filename>` - 下载编辑后的视频

### 增强功能端点

#### POST /edit-enhanced
启动增强版视频编辑任务，支持多模型AI分析。

**请求体参数:**
```json
{
  "input_file": "uploaded_video.mp4",
  "options": {
    "brightness": 1.1,
    "contrast": 1.2,
    "saturation": 1.1
  },
  "preferences": {
    "editing_style": "cinematic",
    "color_grade": "warm",
    "audio_mixing": {
      "music_volume": 0.7,
      "dialogue_volume": 1.0
    }
  },
  "visual_models": ["gpt_vision", "gemini", "qwen"]
}
```

**响应:**
```json
{
  "message": "Enhanced edit task started",
  "task_id": "task_abc123",
  "status": "processing",
  "type": "enhanced",
  "models_used": ["gpt_vision", "gemini", "qwen"]
}
```

## 配置选项

### 环境变量配置
```bash
# API密钥配置（支持多个密钥）
OPENAI_API_KEYS=key1,key2,key3
GEMINI_API_KEYS=key1,key2
QWEN_API_KEYS=key1,key2
MINMAX_API_KEYS=key1,key2
KIMI_API_KEYS=key1,key2
ELEVENLABS_API_KEYS=key1,key2

# 视频处理配置
SCENE_DETECTION_SENSITIVITY=0.3
HIGHLIGHT_EXTRACTION_METHOD=multi_criteria
VIDEO_STABILIZATION_ENABLED=true

# 服务配置
PORT=5001
MAX_CONCURRENT_TASKS=2
ENHANCED_EDITING_ENABLED=true
```

## 技术架构

### 核心组件
1. **EnhancedAIEditor**: 增强版AI编辑器，支持多模型分析
2. **EnhancedVideoProcessor**: 增强版视频处理器，提供更多视频处理功能
3. **EnhancedEditingWorkflow**: 增强版编辑工作流程，支持高级处理管道
4. **APIPoolManager**: API池管理器，支持多密钥轮换和额度管理

### 工作流程
1. **上传**: 视频文件上传到服务器
2. **分析**: 使用多个AI模型进行内容分析
3. **脚本生成**: AI生成详细的编辑脚本
4. **预处理**: 高级场景检测和亮点提取
5. **编辑管道**: 执行多阶段编辑处理
6. **后处理**: 格式转换和质量优化
7. **质量保证**: 自动质量检查
8. **输出**: 生成最终视频文件

## 使用示例

### 启动增强版编辑任务
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "my_video.mp4",
    "visual_models": ["gpt_vision", "gemini"],
    "preferences": {
      "editing_style": "cinematic",
      "color_grade": "warm"
    }
  }'
```

### 多模型AI分析
系统将同时使用多个AI模型分析视频内容：
- **GPT-4 Vision**: 提供详细的视觉内容分析
- **Google Gemini**: 提供多模态理解和推理
- **通义千问**: 提供中文内容理解和分析
- **Moonshot Kimi**: 提供长上下文理解
- **MiniMax**: 提供高质量的多模态分析

## 高级功能

### 1. 多模型融合分析
系统能够融合多个AI模型的分析结果，提供更全面和准确的编辑建议。

### 2. 智能质量保证
- 音视频同步检查
- 颜色一致性检查
- 转场平滑度检查
- 文字可读性检查

### 3. 动态编辑策略
根据视频内容特征动态调整编辑策略：
- 快节奏动作场景采用快速剪切
- 慢节奏剧情场景采用平滑转场
- 人物对话场景突出人声

### 4. 高级视频处理
- 视频稳定化处理
- 高级降噪算法
- 智能色彩分级
- 专业音频混音

## 性能优化

### 1. API密钥管理
- 自动轮换多个API密钥
- 实时额度监控
- 故障自动切换

### 2. 并发处理
- 多任务并发执行
- 资源合理分配
- 内存使用优化

### 3. 缓存机制
- 中间结果缓存
- AI模型响应缓存
- 重复任务去重

## 扩展性

系统设计具有良好的扩展性：
- 新增AI模型支持简单
- 新增视频处理功能便捷
- 新增编辑效果容易
- 新增输出格式灵活