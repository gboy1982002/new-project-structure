# Free AI Implementation Plan for Auto Video Editor

## Overview
考虑到存储限制，我们制定了一个分阶段的免费AI功能实施计划，优先考虑不需要大量存储的解决方案。

## Phase 1: 浏览器端AI集成 (推荐优先级)

### 技术方案：Transformers.js
- **库**: @xenova/transformers
- **特点**: 在浏览器中运行轻量级AI模型
- **优势**:
  - 无需服务器端存储
  - 完全免费
  - 无API密钥要求
  - 数据保留在客户端
- **适用场景**:
  - 视频标题生成
  - 简单文本摘要
  - 基础标签生成

### 实施步骤：
1. 在前端项目中安装Transformers.js
```bash
npm install @xenova/transformers
```

2. 集成轻量级模型（如DistilGPT-2）
```javascript
import { pipeline } from '@xenova/transformers';

const generator = await pipeline('text-generation', 'Xenova/distilgpt2');
const result = await generator('Generate a video title: ', { max_new_tokens: 20 });
```

## Phase 2: 云端API集成

### 方案A: Hugging Face API
- **免费额度**: 约10,000次请求/月
- **模型选择**: 多种文本和图像生成模型
- **实施方式**: 用户提供API密钥

### 方案B: OpenRouter API
- **免费选项**: 部分模型提供免费额度
- **模型多样性**: 聚合多种AI模型
- **实施方式**: 用户可选API密钥

## Phase 3: 可选的本地处理 (适用于存储充足的用户)

### 方案: Ollama
- **存储要求**: >4GB每模型
- **优势**: 完全离线，隐私保护
- **实施方式**: 用户可选安装

## 实施优先级

### 1. 前端AI功能 (最高优先级)
```javascript
// frontend/src/services/ai-service.js
class BrowserAIService {
  constructor() {
    this.isInitialized = false;
    this.generator = null;
  }

  async initialize() {
    if (!this.isInitialized) {
      const { pipeline } = await import('@xenova/transformers');
      this.generator = await pipeline('text-generation', 'Xenova/distilgpt2');
      this.isInitialized = true;
    }
  }

  async generateTitle(prompt) {
    await this.initialize();
    const result = await this.generator(prompt, { 
      max_new_tokens: 30,
      temperature: 0.7 
    });
    return result[0].generated_text;
  }
}
```

### 2. 后端API适配器
```typescript
// backend/src/services/ai/browser-ai.service.ts
@Injectable()
export class BrowserAIService implements AIService {
  async generateText(prompt: string, options: any = {}): Promise<string> {
    // 返回提示给前端处理，或使用备用API
    throw new Error("Browser-based processing requires client-side execution");
  }

  async generateImage(prompt: string, options: any = {}): Promise<string> {
    // 返回占位符或调用云端API
    return `https://placehold.co/800x450?text=${encodeURIComponent(prompt)}`;
  }

  async validateApiKey(apiKey: string): Promise<boolean> {
    return true; // No API key required
  }
}
```

### 3. 更新服务工厂以支持新模式
```typescript
// Enhanced AI Service Factory considering storage constraints
private initializeServices() {
  // 1. Check for browser-based processing (frontend)
  // 2. Fallback to user-provided API keys (HF, OpenRouter, OpenAI)
  // 3. Last resort: Ollama (if storage permits)
  
  // Prioritize services that don't require server-side storage
  if (process.env.HUGGINGFACE_API_KEY) {
    this.primaryService = this.huggingFaceService;
  } else if (process.env.OPENROUTER_API_KEY) {
    this.primaryService = this.openRouterService; // when implemented
  } else {
    // Indicate that browser-based processing is recommended
    this.logger.warn('No cloud AI service configured. Recommend using browser-based AI.');
  }
}
```

## 存储优化策略

### 1. 条件模型下载
- 只有在用户明确请求时才下载本地模型
- 提供存储空间检查
- 提供清理选项

### 2. 渐进式功能
- 基础功能不需要任何AI服务
- AI增强功能可选启用
- 根据可用资源动态调整

### 3. 混合处理
- 简单任务在浏览器中完成
- 复杂任务通过API处理
- 用户可控制处理位置

## 用户体验改进

### 1. 智能服务选择
```javascript
// Determine best AI service based on context
const getOptimalAIService = () => {
  if (isClientCapable()) {
    return 'browser';  // Use browser-based AI
  } else if (hasApiKey('huggingface')) {
    return 'huggingface';  // Use HF API
  } else if (hasApiKey('openrouter')) {
    return 'openrouter';   // Use OpenRouter
  } else if (isOllamaAvailable()) {
    return 'ollama';       // Use local processing
  } else {
    return 'disabled';     // Fallback to manual input
  }
};
```

### 2. 存储感知
- 检测可用存储空间
- 提供存储使用警告
- 自动管理模型缓存

## 总结

这个实施计划针对存储受限的环境进行了优化，优先考虑浏览器端处理和云端API，同时保留了本地处理的选项。通过这种分层方法，用户可以在各种条件下使用AI功能，而不必担心存储空间问题。