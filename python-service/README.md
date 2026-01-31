# 自动视频编辑系统 (视频AI处理微服务)

基于AI的自动视频编辑系统，能够智能分析视频内容并应用专业编辑技巧。

**注意**: 此项目是视频AI处理微服务，通常与其他服务（如NestJS API网关、Next.js前端）配合使用。

## 功能特色

### AI驱动的智能编辑
- **多模型支持**: 支持OpenAI GPT-4 Vision、Google Gemini、阿里通义千问、Moonshot Kimi等多个AI模型
- **内容分析**: 深度分析视频内容、场景、人物、对象
- **智能建议**: 基于内容生成专业的编辑建议和风格推荐
- **多模型融合**: 结合多个AI模型的优势，提供更准确的分析结果

### 高级视频处理
- **场景检测**: 高级场景变化检测算法，支持多种检测方法
- **亮点提取**: 基于运动、人脸、亮度变化等多维度提取视频亮点
- **视频稳定**: 自动视频稳定功能，减少抖动
- **色彩校正**: 高级颜色分级和校正功能

### 多样化编辑效果
- **滤镜效果**: Vintage、Cinematic、Black & White等多种滤镜
- **转场效果**: Cut、Fade、Slide等多种转场效果
- **音频处理**: 音频混音、降噪、EQ调节
- **字幕添加**: 支持样式丰富的字幕添加

### API池管理
- **多密钥轮换**: 自动在多个API密钥间轮换，避免单点故障
- **额度管理**: 实时跟踪API使用额度
- **故障转移**: 自动检测并绕过失效的API密钥
- **负载均衡**: 在多个API密钥间均衡请求负载

### 架构改进 (v0.4.0)
- **数据库持久化**: 完整的数据持久化层，使用SQLAlchemy ORM
- **缓存机制**: Redis或内存缓存层，提升性能
- **API服务层**: 统一的业务逻辑抽象层
- **任务管理集成**: 与数据库集成的任务生命周期管理
- **健康检查**: 内置健康监控端点
- **系统监控**: 实时系统状态和统计数据
- **错误处理**: 完善的错误处理和降级机制
- **智能分析融合**: 结合传统视频分析和AI分析的综合分析能力
- **编辑建议系统**: 基于分析结果生成专业编辑建议

## 项目定位

这是一个**独立的视频AI处理微服务**，主要职责包括：
- 视频内容AI分析
- 自动视频编辑处理
- AI模型集成（通过云端API，非本地模型）

**这不是完整的前后端应用**，而是专注于视频处理和AI分析的服务。

## 与完整架构的关系

如果您正在构建包含NestJS后端和Next.js前端的完整应用，此Python服务可以作为视频处理微服务集成：

```
┌─────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   Next.js       │◄──►│   NestJS         │◄──►│ Python Flask     │
│   Frontend      │    │   API Gateway    │    │   Video Process  │
└─────────────────┘    └──────────────────┘    └──────────────────┘
```

## 安装与配置

### 依赖安装
```bash
pip install -r requirements.txt
```

### 环境配置
```bash
cp .env.example .env
# 编辑 .env 文件并添加API密钥
```

### 环境变量配置
```bash
# .env 文件
DATABASE_URL=sqlite:///./auto_video_editor.db  # 或者使用 PostgreSQL/MySQL
USE_REDIS=false  # 启用Redis缓存
REDIS_HOST=localhost  # Redis主机地址
REDIS_PORT=6379  # Redis端口
MAX_CONCURRENT_TASKS=2  # 最大并发任务数
OPENAI_API_KEYS=sk-key1,sk-key2,sk-key3
GEMINI_API_KEYS=gemini-key1,gemini-key2
QWEN_API_KEYS=dashscope-key1,dashscope-key2
MINMAX_API_KEYS=minmax-key1,minmax-key2
KIMI_API_KEYS=kimi-key1,kimi-key2
ELEVENLABS_API_KEYS=elevenlabs-key1,elevenlabs-key2
```

## API端点

### 基础功能
- `GET /` - 获取API信息和版本
- `GET /health` - 系统健康检查
- `GET /stats` - 系统统计信息
- `POST /upload` - 上传视频文件
- `POST /edit` - 启动基础视频编辑任务
- `POST /edit-enhanced` - 启动增强版视频编辑任务
- `POST /analyze` - 视频内容分析（新功能）
- `GET /status/<task_id>` - 查询任务状态
- `GET /download/<filename>` - 下载编辑后的视频
- `GET /api-keys` - 获取API密钥状态

### 增强功能端点

#### POST /analyze
分析视频内容并生成编辑建议。

**请求体参数:**
```json
{
  "input_file": "uploaded_video.mp4",
  "visual_models": ["gpt_vision", "gemini", "qwen"]
}
```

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

## 使用示例

### 启动服务
```bash
python app.py
```

### 上传视频
```bash
curl -X POST http://localhost:5001/upload \
  -F "video=@/path/to/your/video.mp4"
```

### 分析视频内容
```bash
curl -X POST http://localhost:5001/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "abc123_video.mp4",
    "visual_models": ["gpt_vision", "gemini", "qwen"]
  }'
```

### 启动增强版编辑
```bash
curl -X POST http://localhost:5001/edit-enhanced \
  -H "Content-Type: application/json" \
  -d '{
    "input_file": "abc123_video.mp4",
    "visual_models": ["gpt_vision", "gemini", "qwen"],
    "preferences": {
      "editing_style": "cinematic",
      "color_grade": "warm"
    }
  }'
```

### 检查系统健康
```bash
curl -X GET http://localhost:5001/health
```

### 查看系统统计
```bash
curl -X GET http://localhost:5001/stats
```

## 项目结构
```
auto-video-editor/
├── app.py                 # 主应用入口
├── config.py             # 配置文件
├── requirements.txt      # 依赖包列表
├── .env.example          # 环境变量示例
├── README.md            # 项目说明
├── FEATURES.md          # 功能详解
├── USAGE_EXAMPLES.md    # 使用示例
├── CHANGELOG.md         # 变更日志
├── PROJECT_SUMMARY.md   # 项目总结
├── ARCHITECTURE_OVERVIEW.md # 架构概述
├── FINAL_FEATURES_UPDATE.md # 最新功能更新
├── PROJECT_STRUCTURE_EXPLANATION.md # 项目结构说明
├── COMPREHENSIVE_PROJECT_PLAN.md # 全面项目规划
├── dev-plan.md          # 开发计划
├── run_tests.py         # 运行测试脚本
├── setup.sh             # 安装脚本
├── start.sh             # 启动脚本
├── scripts/             # 脚本文件
├── uploads/             # 上传文件目录
├── outputs/             # 输出文件目录
├── temp/                # 临时文件目录
├── tests/               # 测试文件
│   ├── README.md        # 测试说明
│   ├── test_api.py      # API端点测试
│   ├── test_video_processing.py # 视频处理测试
│   ├── test_ai_analysis.py      # AI分析测试
│   ├── test_database.py         # 数据库测试
│   └── test_cache.py            # 缓存测试
└── src/                 # 源代码目录
    ├── api/             # API接口
    │   └── main.py      # 主API路由
    ├── core/            # 核心功能模块
    │   ├── video_processor.py         # 视频处理
    │   ├── video_processor_simple.py  # 简化版视频处理
    │   ├── enhanced_video_processor.py # 增强版视频处理器
    │   ├── intelligent_video_processor.py # 智能视频处理器
    │   ├── ai_editor.py               # AI编辑器
    │   ├── enhanced_ai_editor.py      # 增强版AI编辑器
    │   ├── advanced_analytics.py      # 高级分析
    │   ├── editing_advisor.py         # 编辑顾问
    │   ├── task_manager.py            # 任务管理
    │   ├── editing_workflow.py        # 编辑工作流程
    │   ├── enhanced_editing_workflow.py # 增强版编辑工作流程
    │   └── api_pool_manager.py        # API池管理器
    ├── database/        # 数据库相关
    │   ├── models.py    # 数据库模型
    │   ├── dao.py       # 数据访问对象
    │   └── database.py  # 数据库连接管理
    ├── services/        # 业务服务层
    │   ├── database_service.py # 数据库服务
    │   ├── api_key_service.py # API密钥服务
    │   └── api_service.py    # API服务层
    ├── cache/           # 缓存层
    │   └── cache_manager.py # 缓存管理器
    ├── models/          # AI模型
    ├── utils/           # 工具函数
    └── tests/           # 测试文件
```

## 架构概览

对于详细的架构信息，请参见 [ARCHITECTURE_OVERVIEW.md](ARCHITECTURE_OVERVIEW.md)。

## 技术栈

- **Python 3.13+**
- **Flask** - Web框架
- **SQLAlchemy** - ORM数据库工具
- **Redis** - 缓存系统
- **OpenAI API** - AI模型
- **MoviePy** - 视频处理
- **OpenCV** - 计算机视觉
- **scenedetect** - 场景检测

## 开发

### 环境要求
- Python 3.13+
- OpenCV
- MoviePy
- Flask
- SQLAlchemy
- Redis (可选)

### 运行开发服务器
```bash
python app.py
```

### 运行测试
```bash
python run_tests.py
```

或者使用pytest:
```bash
python -m pytest tests/ -v
```

## 部署注意事项

当作为微服务部署时：
1. 确保有足够的计算资源处理视频文件
2. 配置适当的API密钥管理和轮换
3. 设置适当的缓存策略
4. 配置健康检查端点用于容器编排

## 与Ollama集成

虽然当前服务使用云端AI API，但可以通过修改AI编辑器模块来支持Ollama本地模型。

## 贡献

欢迎提交Issue和Pull Request来帮助改进这个项目。

## 许可证

[MIT](LICENSE)