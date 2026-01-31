# API池管理文档

## 概述

API池管理器是一个用于管理多个API密钥的系统，支持轮询调度、额度管理、故障转移等功能。它可以显著提高AI模型服务的可用性和稳定性。

## 核心功能

### 1. 轮询调度 (Round Robin)
- 在多个API密钥间轮换使用
- 避免单一密钥达到速率限制
- 提高整体吞吐量

### 2. 额度管理
- 实时跟踪每个密钥的使用情况
- 当额度不足时自动切换到其他密钥
- 支持额度刷新机制

### 3. 故障转移
- 当某个密钥失效时自动切换到其他密钥
- 错误计数机制，多次失败后临时禁用
- 自动恢复机制

### 4. 多种调度策略
- `round_robin`: 依次轮换使用
- `random`: 随机选择
- `least_used`: 选择最近最少使用的
- `highest_quota`: 选择剩余额度最高的

## 配置方法

### 环境变量配置

在 `.env` 文件中配置多个API密钥：

```bash
# 单个密钥（传统方式）
OPENAI_API_KEY=your_primary_key

# 多个密钥（API池方式）- 使用逗号分隔
OPENAI_API_KEYS=key1,key2,key3,key4,key5

GEMINI_API_KEYS=key1,key2,key3
QWEN_API_KEYS=key1,key2,key3
MINMAX_API_KEYS=key1,key2
KIMI_API_KEYS=key1,key2,key3
ELEVENLABS_API_KEYS=key1,key2
```

### 代码中动态添加

```python
from src.core.api_pool_manager import api_pool_manager, ModelType

# 添加单个密钥
api_pool_manager.add_key(ModelType.OPENAI, "your_api_key_here", quota_total=1000.0)

# 添加多个密钥
keys = ["key1", "key2", "key3"]
for key in keys:
    api_pool_manager.add_key(ModelType.GEMINI, key, quota_total=500.0)
```

## 使用方法

### 1. 基本使用

API池管理器会自动从环境变量加载密钥，无需额外配置：

```python
from src.core.model_manager import ModelManager

# 初始化模型管理器（会自动使用API池）
model_manager = ModelManager({})

# 正常调用模型，内部会自动使用API池
result = model_manager.analyze_image_with_gemini("image.jpg")
```

### 2. 查看池状态

```python
# 查看所有模型的池状态
status = model_manager.get_pool_status()
print(status)

# 查看特定模型的池状态
openai_status = model_manager.get_pool_status(ModelType.OPENAI)
print(openai_status)
```

### 3. 手动管理密钥

```python
# 添加新密钥
model_manager.add_api_key(ModelType.QWEN, "new_key_here", quota_total=2000.0)

# 刷新特定密钥的额度
key_info = api_pool_manager.get_key(ModelType.OPENAI)
if key_info:
    api_pool_manager.refresh_quota(key_info, 1000.0)
```

## 支持的模型类型

- `ModelType.OPENAI`: OpenAI系列模型 (GPT-4 Vision, Whisper)
- `ModelType.GEMINI`: Google Gemini系列
- `ModelType.QWEN`: 阿里通义千问
- `ModelType.MINMAX`: MinMax模型
- `ModelType.KIMI`: Kimi模型
- `ModelType.ELEVENLABS`: ElevenLabs语音合成

## 最佳实践

### 1. 密钥管理
- 使用至少2-3个密钥以确保高可用性
- 定期轮换密钥以避免长期使用单一密钥
- 监控额度使用情况，及时补充

### 2. 额度设置
- 根据API提供商的定价模型设置合理的额度
- 考虑突发流量，预留足够的额度缓冲

### 3. 错误处理
- 实现重试机制
- 记录详细的错误日志
- 设置告警机制

## 性能优化

### 1. 并发安全
- 所有操作都是线程安全的
- 使用锁机制防止竞态条件

### 2. 内存效率
- 按需加载密钥信息
- 定期清理无效的密钥

### 3. 响应时间
- 快速密钥选择算法
- 最小化额外开销

## 监控和维护

### 1. 监控指标
- 可用密钥数量
- 总剩余额度
- 请求成功率
- 故障密钥数量

### 2. 日志记录
- 密钥切换事件
- 额度使用情况
- 错误和故障信息

### 3. 维护任务
- 定期检查密钥有效性
- 清理过期密钥
- 补充额度

## 故障排除

### 常见问题

1. **没有可用的密钥**
   - 检查环境变量是否正确设置
   - 确认密钥格式是否正确
   - 检查额度是否充足

2. **轮询不工作**
   - 检查密钥数量是否大于1
   - 确认密钥状态是否正常

3. **额度计算不准确**
   - 检查额度估算逻辑
   - 确认API调用计费方式