# 多模型支持文档

## 支持的AI模型

### 1. OpenAI系列
- **GPT-4 Vision**: 图像内容分析和理解
- **Whisper**: 语音识别和转录

### 2. Google Gemini系列
- **Gemini Pro Vision**: 高质量图像内容分析
- 支持多模态输入，理解复杂视觉内容

### 3. 阿里巴巴通义系列
- **Qwen-VL-Max**: 中文场景下优异的图像理解能力
- 专为中文用户优化

### 4. 语音合成模型
- **ElevenLabs**: 高质量语音合成

### 5. 新兴AI模型
- **MinMax**: 多模态AI能力
- **Kimi**: 月之暗面大模型

### 6. 本地模型
- **CLIP**: 图像-文本匹配
- **SceneDetect**: 场景检测

## 模型选择策略

### 默认模型
- 视觉分析: GPT-4 Vision (fallback: Gemini, Qwen)
- 语音识别: Whisper
- 语音合成: ElevenLabs

### 模型切换
系统支持在任务级别指定使用的模型:

```python
# 示例: 指定使用Gemini进行视觉分析
params = {
    'input_file': 'video.mp4',
    'visual_model': 'gemini',  # 可选: gpt_vision, gemini, qwen, minmax, kimi
    'options': {}
}
```

## 配置要求

### API密钥配置
```bash
# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# 阿里通义千问
DASHSCOPE_API_KEY=your_dashscope_api_key

# ElevenLabs
ELEVENLABS_API_KEY=your_elevenlabs_api_key
```

## 使用示例

### 1. 多模型视觉分析
```python
from src.core.ai_editor import AIEditor

editor = AIEditor()

# 使用默认模型 (GPT-4 Vision)
result1 = editor.analyze_visual_content('video.mp4')

# 指定使用Gemini
result2 = editor.analyze_visual_content('video.mp4', model_preference='gemini')

# 指定使用Qwen (中文)
result3 = editor.analyze_visual_content('video.mp4', model_preference='qwen')
```

### 2. 模型性能对比
系统会自动记录不同模型的分析结果，便于对比和选择最适合的模型。

## 模型选择建议

### 国际场景
- **GPT-4 Vision**: 英文内容分析首选
- **Gemini Pro Vision**: 复杂视觉任务，高质量要求

### 中文场景
- **Qwen-VL-Max**: 中文内容理解首选
- 提供更符合中文语境的分析结果

### 新兴AI能力
- **MinMax**: 适用于多模态任务
- **Kimi**: 适用于复杂推理任务

### 实时性要求
- 根据API响应时间动态选择最优模型

## 扩展性

系统架构支持轻松集成更多AI模型:
1. 创建新的模型包装类继承BaseModel
2. 实现process方法
3. 在ModelManager中注册
4. 在AIEditor中提供接口

## 错误处理和降级

- 当首选模型不可用时，自动切换到备用模型
- 无API密钥时使用本地模型或默认行为
- 详细日志记录模型调用情况