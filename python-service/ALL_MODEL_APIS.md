# 所有AI模型API密钥获取指南

## 1. OpenAI API Key
**用途**: GPT-4 Vision（图像分析）、Whisper（语音识别）
**接口类型**: 原生OpenAI接口

**获取步骤**:
1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 登录或注册账户
3. 进入 "API Keys" 页面
4. 点击 "Create new secret key"
5. 复制生成的密钥并妥善保存
6. 在项目中设置环境变量 `OPENAI_API_KEY=your_key_here`

## 2. Google Gemini API Key
**用途**: Gemini Pro Vision（高质量图像分析）
**接口类型**: Google专有接口

**获取步骤**:
1. 访问 [Google AI Studio](https://aistudio.google.com/)
2. 使用Google账户登录
3. 点击 "Get API Key" 或 "Create API Key"
4. 选择或创建项目
5. 点击 "Create API Key"
6. 复制API密钥并保存
7. 在项目中设置环境变量 `GEMINI_API_KEY=your_key_here`

## 3. 阿里云通义千问API Key (DashScope)
**用途**: Qwen-VL-Max（中文场景优化的图像分析）
**接口类型**: 阿里专有接口

**获取步骤**:
1. 访问 [阿里云百炼平台](https://bailian.console.aliyun.com/)
2. 注册阿里云账户并登录
3. 搜索 "DashScope" 或 "通义万相"
4. 进入DashScope产品页面
5. 点击 "立即开通" 或 "免费试用"
6. 在控制台中找到 "API-KEY管理"
7. 点击 "创建新的API-KEY"
8. 复制API密钥并保存
9. 在项目中设置环境变量 `DASHSCOPE_API_KEY=your_key_here`

## 4. ElevenLabs API Key
**用途**: 语音合成（视频配音）
**接口类型**: ElevenLabs专有接口

**获取步骤**:
1. 访问 [ElevenLabs Console](https://elevenlabs.io/app/voice-lab)
2. 注册或登录账户
3. 进入 "Profile" 页面
4. 点击 "API Keys" 标签
5. 复制默认API Key或创建新Key
6. 在项目中设置环境变量 `ELEVENLABS_API_KEY=your_key_here`

## 5. MinMax AI API Key
**用途**: MinMax的多模态AI模型（文本、图像分析）
**接口类型**: MinMax专有接口

**获取步骤**:
1. 访问 [MinMax官网](https://www.minimaxi.com/)
2. 注册账户并登录
3. 进入开发者中心或API控制台
4. 申请API访问权限
5. 在API密钥管理页面创建新的API密钥
6. 复制API密钥并妥善保存
7. 在项目中设置环境变量 `MINMAX_API_KEY=your_key_here`

## 6. Kimi API Key (月之暗面)
**用途**: Kimi大模型（多模态理解和生成）
**接口类型**: 月之暗面专有接口

**获取步骤**:
1. 访问 [Kimi官网](https://www.kimi.com/)
2. 注册开发者账户
3. 申请API访问权限（可能需要审核）
4. 在控制台中获取API密钥
5. 复制API密钥并保存
6. 在项目中设置环境变量 `KIMI_API_KEY=your_key_here`

## 完整环境变量配置

创建 `.env` 文件并添加以下内容：

```bash
# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here

# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# 阿里通义千问 API
DASHSCOPE_API_KEY=your_dashscope_api_key_here

# ElevenLabs API
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here

# MinMax API
MINMAX_API_KEY=your_minmax_api_key_here

# Kimi API
KIMI_API_KEY=your_kimi_api_key_here

# 模型配置
WHISPER_MODEL_TYPE=base  # tiny, base, small, medium, large
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # 示例声音ID
```

## 模型接口类型汇总

### OpenAI兼容接口
- OpenAI (原生)

### 专有接口
- Google Gemini
- 阿里通义千问 (DashScope)
- ElevenLabs
- MinMax
- Kimi (月之暗面)

## 模型选择建议

- **英文内容分析**: 优先使用 OpenAI GPT-4 Vision 或 Google Gemini
- **中文内容分析**: 优先使用 阿里通义千问 Qwen-VL-Max
- **高质量图像分析**: Google Gemini Pro Vision
- **新兴AI能力**: MinMax, Kimi
- **语音合成**: ElevenLabs

## 配置验证

设置完成后，可以通过以下方式验证配置是否生效：

```bash
# 检查环境变量是否设置
echo $OPENAI_API_KEY
echo $GEMINI_API_KEY
echo $DASHSCOPE_API_KEY
echo $ELEVENLABS_API_KEY
echo $MINMAX_API_KEY
echo $KIMI_API_KEY
```

所有API密钥都可以在对应的开发者平台上进行管理，包括查看使用量、创建新密钥、删除旧密钥等操作。