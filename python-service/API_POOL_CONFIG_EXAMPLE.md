# API池配置示例

## 环境变量配置示例

创建 `.env` 文件：

```bash
# OpenAI API - 使用多个密钥以提高可用性
OPENAI_API_KEYS=sk-key1,sk-key2,sk-key3,sk-key4,sk-key5

# Google Gemini API
GEMINI_API_KEYS=gemini-key1,gemini-key2,gemini-key3

# 阿里通义千问 API
QWEN_API_KEYS=dashscope-key1,dashscope-key2

# MinMax API
MINMAX_API_KEYS=minmax-key1,minmax-key2

# Kimi API
KIMI_API_KEYS=kimi-key1,kimi-key2

# ElevenLabs API
ELEVENLABS_API_KEYS=elevenlabs-key1,elevenlabs-key2

# 模型配置
WHISPER_MODEL_TYPE=base  # tiny, base, small, medium, large
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM  # 示例声音ID
```

## Python代码配置示例

### 1. 基本配置

```python
from src.core.model_manager import ModelManager

# 初始化模型管理器（会自动从环境变量加载密钥）
model_manager = ModelManager({})

# 正常使用各种模型功能
audio_analysis = model_manager.transcribe_audio('audio.wav')
image_analysis = model_manager.analyze_image('image.jpg')
gemini_analysis = model_manager.analyze_image_with_gemini('image.jpg')
qwen_analysis = model_manager.analyze_image_with_qwen('image.jpg')
```

### 2. 动态添加密钥

```python
from src.core.api_pool_manager import api_pool_manager, ModelType

# 添加新的API密钥
api_pool_manager.add_key(ModelType.OPENAI, 'your_new_openai_key', quota_total=1000.0)
api_pool_manager.add_key(ModelType.GEMINI, 'your_new_gemini_key', quota_total=500.0)

# 检查池状态
status = api_pool_manager.get_pool_status(ModelType.OPENAI)
print(f"OpenAI: {status['active_keys']} active keys")
```

### 3. 监控和管理

```python
# 获取所有模型的池状态
all_status = model_manager.get_pool_status()
for model_name, status in all_status.items():
    print(f"{model_name}: {status['active_keys']}/{status['total_keys']} active")

# 检查特定模型状态
openai_status = model_manager.get_pool_status(ModelType.OPENAI)
print(f"OpenAI remaining quota: {openai_status['total_remaining_quota']}")
```

## 部署配置示例

### Docker配置

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY . .

# 设置环境变量
ENV OPENAI_API_KEYS=your_keys_here
ENV GEMINI_API_KEYS=your_keys_here
ENV QWEN_API_KEYS=your_keys_here

RUN pip install -r requirements.txt

CMD ["python", "app.py"]
```

### Kubernetes配置

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  OPENAI_API_KEYS: "key1,key2,key3"
  GEMINI_API_KEYS: "key1,key2"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: video-editor
spec:
  replicas: 3
  template:
    spec:
      containers:
      - name: video-editor
        image: your-image
        envFrom:
        - configMapRef:
            name: api-config
```

## 最佳实践配置

### 1. 生产环境配置

```bash
# 生产环境建议使用至少3-5个密钥
OPENAI_API_KEYS=prod-key1,prod-key2,prod-key3,backup-key1,backup-key2

# 根据使用量设置额度
# 假设每月使用额度，设置略高于预期使用量
OPENAI_QUOTA_PER_KEY=10000.0
GEMINI_QUOTA_PER_KEY=5000.0
QWEN_QUOTA_PER_KEY=8000.0
```

### 2. 开发环境配置

```bash
# 开发环境可以使用较少的密钥
OPENAI_API_KEYS=dev-key1,test-key1
GEMINI_API_KEYS=test-gemini-key1

# 较小的额度用于测试
OPENAI_QUOTA_PER_KEY=100.0
```

## 故障转移配置

### 1. 密钥失效处理

```python
def handle_api_failure(model_manager, model_type, key_info):
    """处理API密钥失效"""
    from src.core.api_pool_manager import api_pool_manager
    
    # 禁用失效的密钥
    api_pool_manager.disable_key(key_info, reason="API returned error")
    
    # 记录日志
    print(f"Disabled key {key_info.key[:10]}... due to failure")
    
    # 尝试使用其他密钥
    new_key_info = api_pool_manager.get_key(model_type)
    if new_key_info:
        print(f"Switched to new key {new_key_info.key[:10]}...")
        return True
    else:
        print("No available keys in pool!")
        return False
```

### 2. 额度过低处理

```python
def check_and_refill_quotas(model_manager):
    """检查并补充额度"""
    from src.core.api_pool_manager import api_pool_manager, ModelType
    
    # 检查各模型额度
    for model_type in ModelType:
        status = api_pool_manager.get_pool_status(model_type)
        
        # 如果剩余额度低于阈值，可以采取措施
        if status['total_remaining_quota'] < 100:  # 假设阈值为100
            print(f"Low quota for {model_type.value}: {status['total_remaining_quota']}")
            # 这里可以触发告警或自动补充额度
```

## 监控配置

### 1. Prometheus指标导出

```python
def export_prometheus_metrics():
    """导出Prometheus监控指标"""
    from src.core.api_pool_manager import api_pool_manager, ModelType
    
    metrics = []
    
    for model_type in ModelType:
        status = api_pool_manager.get_pool_status(model_type)
        
        metrics.append(f"api_pool_total_keys{{model=\"{model_type.value}\"}} {status['total_keys']}")
        metrics.append(f"api_pool_active_keys{{model=\"{model_type.value}\"}} {status['active_keys']}")
        metrics.append(f"api_pool_remaining_quota{{model=\"{model_type.value}\"}} {status['total_remaining_quota']}")
    
    return "\\n".join(metrics)
```

以上配置示例展示了如何在不同环境中使用API池管理功能，以确保AI模型服务的高可用性和稳定性。