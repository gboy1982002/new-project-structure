# AI模型安装和配置指南

## 安装依赖

### 基础依赖
```bash
cd ~/projects/auto-video-editor
pip install -r model_requirements.txt --break-system-packages
```

### 可选模型库
如果需要使用特定模型，请单独安装：

#### Google Gemini
```bash
pip install google-generativeai
```

#### 阿里通义千问
```bash
pip install dashscope
```

#### ElevenLabs语音合成
```bash
pip install elevenlabs
```

#### CLIP模型
```bash
pip install git+https://github.com/openai/CLIP.git
```

## API密钥配置

### 环境变量配置
创建 `.env` 文件:

```bash
# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# 阿里通义千问 API
DASHSCOPE_API_KEY=your_dashscope_api_key_here

# ElevenLabs API
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here

# 模型配置
WHISPER_MODEL_TYPE=base  # tiny, base, small, medium, large
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
```

### 在代码中配置
```python
config = {
    'openai_api_key': 'your_openai_key',
    'gemini_api_key': 'your_gemini_key', 
    'qwen_api_key': 'your_qwen_key',
    'elevenlabs_api_key': 'your_elevenlabs_key'
}

model_manager = ModelManager(config)
```

## 模型使用示例

### 基础使用
```python
from src.core.model_manager import ModelManager
from src.core.ai_editor import AIEditor

# 配置模型
config = {
    'openai_api_key': os.getenv('OPENAI_API_KEY'),
    'gemini_api_key': os.getenv('GEMINI_API_KEY'),
    'qwen_api_key': os.getenv('DASHSCOPE_API_KEY')
}

# 初始化管理器
model_manager = ModelManager(config)
ai_editor = AIEditor(api_key=config['openai_api_key'])

# 分析视频
audio_analysis = ai_editor.analyze_audio_content('video.mp4')
visual_analysis = ai_editor.analyze_visual_content('video.mp4', model_preference='gpt_vision')
```

### 多模型比较
```python
# 使用不同模型分析同一视频帧
gemini_result = model_manager.analyze_image_with_gemini('frame.jpg')
qwen_result = model_manager.analyze_image_with_qwen('frame.jpg')
gpt_result = model_manager.analyze_image('frame.jpg')

# 比较结果
results = {
    'gemini': gemini_result,
    'qwen': qwen_result, 
    'gpt_vision': gpt_result
}
```

## 模型性能调优

### 选择最佳模型
根据不同场景选择合适的模型：

- **英文内容**: GPT-4 Vision 或 Gemini
- **中文内容**: Qwen-VL-Max
- **高质量图像分析**: Gemini Pro Vision
- **实时处理**: 选择响应最快的可用模型

### 模型加载优化
```python
# 按需加载模型
model_manager = ModelManager({
    'openai_api_key': 'only_if_needed',
    # 其他模型API密钥按需配置
})
```

## 故障排除

### 常见问题
1. **"library not found"**: 运行相应pip install命令
2. **API密钥错误**: 检查.env文件或配置字典
3. **模型响应慢**: 检查网络连接或切换到其他模型

### 模型健康检查
```python
# 检查模型可用性
def check_model_health(model_manager):
    checks = {
        'gpt_vision': lambda: model_manager.analyze_image('test.jpg'),
        'gemini': lambda: model_manager.analyze_image_with_gemini('test.jpg'),
        'qwen': lambda: model_manager.analyze_image_with_qwen('test.jpg'),
        'whisper': lambda: model_manager.transcribe_audio('test.wav')
    }
    
    results = {}
    for model_name, check_func in checks.items():
        try:
            result = check_func()
            results[model_name] = {'status': 'OK', 'result': result}
        except Exception as e:
            results[model_name] = {'status': 'ERROR', 'error': str(e)}
    
    return results
```

## API密钥获取

### OpenAI API Key
1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 登录账户
3. 进入 "API Keys" 页面
4. 创建新的 Secret Key

### Google Gemini API Key
1. 访问 [Google AI Studio](https://aistudio.google.com/)
2. 创建项目
3. 启用 Gemini API
4. 创建 API Key

### 阿里通义千问 API Key
1. 访问 [阿里云百炼平台](https://www.aliyun.com/product/dashscope)
2. 注册账号
3. 获取 DashScope API Key

### ElevenLabs API Key
1. 访问 [ElevenLabs Console](https://elevenlabs.io/app/voice-lab)
2. 登录账户
3. 进入 "Profile" -> "API Keys"
4. 复制 API Key

## 最佳实践

1. **安全性**: 妥善保管API密钥，不要硬编码在代码中
2. **成本控制**: 监控API使用量，设置预算提醒
3. **容错性**: 实现模型降级策略
4. **性能**: 根据任务需求选择最合适模型
5. **缓存**: 对重复分析的内容实现缓存机制