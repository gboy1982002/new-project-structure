"""
模型管理器 - 统一管理各种AI模型
"""
import os
import logging
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
from .api_pool_manager import api_pool_manager, ModelType


class BaseModel(ABC):
    """
    模型基类，定义统一接口
    """
    
    def __init__(self, api_key: Optional[str] = None, model_type: Optional[ModelType] = None):
        self.api_key = api_key or os.getenv('MODEL_API_KEY')
        self.model_type = model_type
        self.logger = logging.getLogger(__name__)
        
        # 如果提供了model_type，使用API池
        if model_type:
            self.use_api_pool = True
            self.pool_manager = api_pool_manager
        else:
            self.use_api_pool = False
    
    def _get_api_key(self) -> Optional[str]:
        """
        获取API密钥，优先使用API池
        """
        if self.use_api_pool and self.model_type:
            key_info = self.pool_manager.get_key(self.model_type, strategy="round_robin")
            if key_info and self.pool_manager.check_quota(key_info):
                return key_info.key
            else:
                self.logger.warning(f"No available keys in pool for {self.model_type.value}")
                return None
        else:
            return self.api_key
    
    def _update_quota(self, key_info, usage: float = 1.0, success: bool = True):
        """
        更新额度使用情况
        """
        if self.use_api_pool and key_info:
            self.pool_manager.update_quota(key_info, usage, success)
    
    @abstractmethod
    def process(self, *args, **kwargs) -> Any:
        """
        处理输入并返回结果
        """
        pass


class WhisperTranscriber(BaseModel):
    """
    Whisper语音转文字模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # 先调用父类初始化，传入模型类型
        super().__init__(api_key, ModelType.OPENAI)  # 使用API池管理
        self.model_type_value = os.getenv('WHISPER_MODEL_TYPE', 'base')  # tiny, base, small, medium, large
        self.current_key_info = None
        try:
            import openai
            from openai import OpenAI
            effective_api_key = self._get_api_key()
            if effective_api_key:
                self.client = OpenAI(api_key=effective_api_key)
                # 记录当前使用的密钥信息，用于后续额度更新
                if self.use_api_pool:
                    self.current_key_info = self.pool_manager.get_key(ModelType.OPENAI, strategy="round_robin")
            else:
                self.client = None  # 不创建无密钥的客户端
        except ImportError:
            self.client = None
            self.logger.warning("OpenAI library not found. Whisper functionality will be disabled.")
    
    def process(self, audio_file_path: str, language: str = "en") -> Dict[str, Any]:
        """
        将音频文件转为文字
        
        Args:
            audio_file_path: 音频文件路径
            language: 目标语种
            
        Returns:
            包含转录结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.OPENAI, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "text": "",
                    "segments": [],
                    "language": language,
                    "error": "No available API keys in pool"
                }
            
            # 使用获取到的密钥创建客户端
            try:
                import openai
                from openai import OpenAI
                self.client = OpenAI(api_key=key_info.key)
                self.current_key_info = key_info
            except Exception as e:
                self.logger.error(f"Failed to create OpenAI client with pooled key: {str(e)}")
                self.pool_manager.update_quota(key_info, 0, success=False)
                return {
                    "text": "",
                    "segments": [],
                    "language": language,
                    "error": f"Failed to initialize client: {str(e)}"
                }
        
        if not self.client:
            return {
                "text": "",
                "segments": [],
                "language": language,
                "error": "OpenAI library not available"
            }
        
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language
                )
            
            # 更新额度使用
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=1.0, success=True)
            
            return {
                "text": transcript.text,
                "segments": [],  # Whisper API doesn't return segments directly
                "language": language,
                "success": True
            }
        except Exception as e:
            self.logger.error(f"Whisper transcription failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "text": "",
                "segments": [],
                "language": language,
                "error": str(e),
                "success": False
            }


class GPTVisionAnalyzer(BaseModel):
    """
    GPT-4 Vision图像分析模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        # 先调用父类初始化，传入模型类型
        super().__init__(api_key, ModelType.OPENAI)  # 使用API池管理
        self.current_key_info = None
        try:
            import openai
            from openai import OpenAI
            effective_api_key = self._get_api_key()
            if effective_api_key:
                self.client = OpenAI(api_key=effective_api_key)
                # 记录当前使用的密钥信息，用于后续额度更新
                if self.use_api_pool:
                    self.current_key_info = self.pool_manager.get_key(ModelType.OPENAI, strategy="round_robin")
            else:
                self.client = None  # 不创建无密钥的客户端
        except ImportError:
            self.client = None
            self.logger.warning("OpenAI library not found. GPT Vision functionality will be disabled.")
    
    def process(self, image_path: str, prompt: str = "Describe this image in detail.") -> Dict[str, Any]:
        """
        分析图像内容
        
        Args:
            image_path: 图像文件路径
            prompt: 分析提示词
            
        Returns:
            包含分析结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.OPENAI, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": "No available API keys in pool"
                }
            
            # 使用获取到的密钥创建客户端
            try:
                import openai
                from openai import OpenAI
                self.client = OpenAI(api_key=key_info.key)
                self.current_key_info = key_info
            except Exception as e:
                self.logger.error(f"Failed to create OpenAI client with pooled key: {str(e)}")
                self.pool_manager.update_quota(key_info, 0, success=False)
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": f"Failed to initialize client: {str(e)}"
                }
        
        if not self.client:
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": "OpenAI library not available"
            }
        
        try:
            import base64
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = self.client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "high"
                                },
                            },
                        ],
                    }
                ],
                max_tokens=500,
            )
            
            content = response.choices[0].message.content
            
            # 更新额度使用
            if self.current_key_info:
                # 假设每次调用消耗一定额度，这里使用估算值
                estimated_usage = len(content) / 1000  # 根据响应长度估算
                self._update_quota(self.current_key_info, usage=estimated_usage, success=True)
            
            return {
                "description": content,
                "objects": [],  # Would extract objects from content in a full implementation
                "style": "",    # Would determine style from content
                "success": True
            }
        except Exception as e:
            self.logger.error(f"GPT Vision analysis failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }


class ElevenLabsTTS(BaseModel):
    """
    ElevenLabs语音合成模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        self.voice_id = os.getenv('ELEVENLABS_VOICE_ID', '21m00Tcm4TlvDq8ikWAM')
        try:
            from elevenlabs import generate, stream, set_api_key
            self.set_api_key = set_api_key
            self.generate = generate
            self.stream = stream
            if self.api_key:
                self.set_api_key(self.api_key)
        except ImportError:
            self.generate = None
            self.logger.warning("ElevenLabs library not found. TTS functionality will be disabled.")
    
    def process(self, text: str, voice_settings: Optional[Dict] = None) -> str:
        """
        将文字转换为语音
        
        Args:
            text: 要转换的文字
            voice_settings: 声音设置
            
        Returns:
            音频文件路径
        """
        if not self.generate:
            return ""
        
        try:
            audio_stream = self.generate(
                text=text,
                voice=self.voice_id,
                model="eleven_multilingual_v2"
            )
            
            # 保存音频到临时文件
            import tempfile
            import wave
            import io
            
            # 这是一个简化的实现 - 实际实现会更复杂
            # 实际上需要处理音频流并保存为文件
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
                # 在这里实际实现音频保存
                # 由于elevenlabs库的具体实现可能有所不同，这里简化处理
                pass
            
            return tmp_file.name
        except Exception as e:
            self.logger.error(f"ElevenLabs TTS failed: {str(e)}")
            return ""


class CLIPImageTextMatcher(BaseModel):
    """
    CLIP图像-文本匹配模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key)
        try:
            import torch
            import clip
            self.torch = torch
            self.clip = clip
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
        except ImportError:
            self.model = None
            self.logger.warning("CLIP library not found. Image-text matching functionality will be disabled.")
    
    def process(self, image_path: str, texts: List[str]) -> Dict[str, Any]:
        """
        匹配图像与文本相似度
        
        Args:
            image_path: 图像文件路径
            texts: 要匹配的文本列表
            
        Returns:
            包含匹配结果的字典
        """
        if not self.model:
            return {
                "matches": [],
                "best_match": "",
                "scores": [],
                "error": "CLIP library not available"
            }
        
        try:
            from PIL import Image
            import requests
            from io import BytesIO
            
            # 加载图像
            image = Image.open(image_path)
            image_input = self.preprocess(image).unsqueeze(0).to(self.device)
            
            # 处理文本
            text_inputs = self.clip.tokenize(texts).to(self.device)
            
            # 计算相似度
            with self.torch.no_grad():
                logits_per_image, logits_per_text = self.model(image_input, text_inputs)
                probs = logits_per_image.softmax(dim=-1).cpu().numpy()[0]
            
            # 创建结果
            matches = [{"text": text, "score": float(score)} for text, score in zip(texts, probs)]
            best_match = texts[probs.argmax()] if len(probs) > 0 else ""
            
            return {
                "matches": matches,
                "best_match": best_match,
                "scores": probs.tolist(),
                "success": True
            }
        except Exception as e:
            self.logger.error(f"CLIP matching failed: {str(e)}")
            return {
                "matches": [],
                "best_match": "",
                "scores": [],
                "error": str(e),
                "success": False
            }


class ModelManager:
    """
    模型管理器，统一管理所有模型
    """
    
    def __init__(self, config: Optional[Dict[str, str]] = None):
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # 初始化模型，现在使用API池管理
        self.whisper = WhisperTranscriber()  # 这个会在内部使用ModelType.OPENAI
        self.gpt_vision = GPTVisionAnalyzer()  # 这个会在内部使用ModelType.OPENAI
        
        elevenlabs_api_key = config.get('elevenlabs_api_key')
        self.elevenlabs = ElevenLabsTTS(elevenlabs_api_key) if elevenlabs_api_key else ElevenLabsTTS()
        
        # CLIP是本地模型，不需要API密钥
        self.clip = CLIPImageTextMatcher()
        
        # 新增模型，全部使用API池管理
        self.gemini = GeminiAnalyzer()
        self.qwen = QwenAnalyzer()
        self.minmax = MinMaxAnalyzer()
        self.kimi = KimiAnalyzer()
    
    def transcribe_audio(self, audio_file_path: str, language: str = "en") -> Dict[str, Any]:
        """
        转录音频文件
        """
        return self.whisper.process(audio_file_path, language)
    
    def analyze_image(self, image_path: str, prompt: str = "Describe this image in detail.") -> Dict[str, Any]:
        """
        分析图像内容
        """
        return self.gpt_vision.process(image_path, prompt)
    
    def generate_voice(self, text: str, voice_settings: Optional[Dict] = None) -> str:
        """
        生成语音
        """
        return self.elevenlabs.process(text, voice_settings)
    
    def match_image_text(self, image_path: str, texts: List[str]) -> Dict[str, Any]:
        """
        匹配图像与文本
        """
        return self.clip.process(image_path, texts)
    
    def analyze_image_with_gemini(self, image_path: str, prompt: str = "Describe this image in detail.") -> Dict[str, Any]:
        """
        使用Gemini分析图像内容
        """
        return self.gemini.process(image_path, prompt)
    
    def analyze_image_with_qwen(self, image_path: str, prompt: str = "请详细描述这张图片。") -> Dict[str, Any]:
        """
        使用通义千问分析图像内容
        """
        return self.qwen.process(image_path, prompt)
    
    def analyze_image_with_minmax(self, image_path: str, prompt: str = "Please describe this image in detail.") -> Dict[str, Any]:
        """
        使用MinMax分析图像内容
        """
        return self.minmax.process(image_path, prompt)
    
    def analyze_image_with_kimi(self, image_path: str, prompt: str = "Please describe this image in detail.") -> Dict[str, Any]:
        """
        使用Kimi分析图像内容
        """
        return self.kimi.process(image_path, prompt)
    
    def get_pool_status(self, model_type: Optional[ModelType] = None) -> Dict[str, Any]:
        """
        获取API池状态
        
        Args:
            model_type: 模型类型，如果为None则返回所有模型的状态
            
        Returns:
            池状态信息
        """
        return api_pool_manager.get_pool_status(model_type)
    
    def add_api_key(self, model_type: ModelType, key: str, quota_total: float = 1000.0) -> bool:
        """
        添加API密钥到池中
        
        Args:
            model_type: 模型类型
            key: API密钥
            quota_total: 总额度
            
        Returns:
            是否添加成功
        """
        return api_pool_manager.add_key(model_type, key, quota_total)


class GeminiAnalyzer(BaseModel):
    """
    Google Gemini图像分析模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key, ModelType.GEMINI)  # 使用API池管理
        self.current_key_info = None
        try:
            import google.generativeai as genai
            self.genai = genai
            effective_api_key = self._get_api_key()
            if effective_api_key:
                self.genai.configure(api_key=effective_api_key)
                self.model = self.genai.GenerativeModel('gemini-pro-vision')
                # 记录当前使用的密钥信息，用于后续额度更新
                if self.use_api_pool:
                    self.current_key_info = self.pool_manager.get_key(ModelType.GEMINI, strategy="round_robin")
            else:
                self.model = None
        except ImportError:
            self.model = None
            self.logger.warning("Google Generative AI library not found. Gemini functionality will be disabled.")
    
    def process(self, image_path: str, prompt: str = "Describe this image in detail.") -> Dict[str, Any]:
        """
        使用Gemini分析图像内容
        
        Args:
            image_path: 图像文件路径
            prompt: 分析提示词
            
        Returns:
            包含分析结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.GEMINI, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": "No available API keys in pool"
                }
            
            # 使用获取到的密钥配置API
            try:
                import google.generativeai as genai
                self.genai.configure(api_key=key_info.key)
                self.model = self.genai.GenerativeModel('gemini-pro-vision')
                self.current_key_info = key_info
            except Exception as e:
                self.logger.error(f"Failed to configure Gemini with pooled key: {str(e)}")
                self.pool_manager.update_quota(key_info, 0, success=False)
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": f"Failed to initialize Gemini: {str(e)}"
                }
        
        if not self.model:
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": "Google Generative AI library not available"
            }
        
        try:
            import PIL.Image
            img = PIL.Image.open(image_path)
            
            response = self.model.generate_content([prompt, img])
            
            # 更新额度使用
            if self.current_key_info:
                # 假设每次调用消耗一定额度，这里使用估算值
                estimated_usage = len(response.text) / 1000 if response.text else 0.1  # 根据响应长度估算
                self._update_quota(self.current_key_info, usage=estimated_usage, success=True)
            
            return {
                "description": response.text,
                "objects": [],  # Would extract objects from content in a full implementation
                "style": "",    # Would determine style from content
                "success": True
            }
        except Exception as e:
            self.logger.error(f"Gemini analysis failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }


class QwenAnalyzer(BaseModel):
    """
    通义千问图像分析模型
    """
    
    def __init__(self, api_key: Optional[str] = None, dashscope_api_key: Optional[str] = None):
        # 使用dashscope_api_key作为主API密钥
        super().__init__(dashscope_api_key, ModelType.QWEN)  # 使用API池管理
        self.dashscope_api_key = dashscope_api_key or api_key or os.getenv('DASHSCOPE_API_KEY')
        self.current_key_info = None
        try:
            import dashscope
            self.dashscope = dashscope
            effective_api_key = self._get_api_key()
            if effective_api_key:
                self.dashscope.api_key = effective_api_key
                # 记录当前使用的密钥信息，用于后续额度更新
                if self.use_api_pool:
                    self.current_key_info = self.pool_manager.get_key(ModelType.QWEN, strategy="round_robin")
        except ImportError:
            self.dashscope = None
            self.logger.warning("DashScope library not found. Qwen functionality will be disabled.")
    
    def process(self, image_path: str, prompt: str = "请详细描述这张图片。") -> Dict[str, Any]:
        """
        使用通义千问分析图像内容
        
        Args:
            image_path: 图像文件路径
            prompt: 分析提示词
            
        Returns:
            包含分析结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.QWEN, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": "No available API keys in pool"
                }
            
            # 使用获取到的密钥配置API
            try:
                import dashscope
                self.dashscope.api_key = key_info.key
                self.current_key_info = key_info
            except Exception as e:
                self.logger.error(f"Failed to configure Qwen with pooled key: {str(e)}")
                self.pool_manager.update_quota(key_info, 0, success=False)
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": f"Failed to initialize Qwen: {str(e)}"
                }
        
        if not self.dashscope:
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": "DashScope library not available"
            }
        
        try:
            from pathlib import Path
            import base64
            
            # 读取图片并编码
            with open(image_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            
            response = self.dashscope.MultiModalConversation.call(
                model='qwen-vl-max',
                messages=[
                    {
                        'role': 'user',
                        'content': [
                            {'image': f'data:image/jpg;base64,{encoded_string}'},
                            {'text': prompt}
                        ]
                    }
                ]
            )
            
            description = response.output.choices[0].message.content[0]['text']
            
            # 更新额度使用
            if self.current_key_info:
                # 假设每次调用消耗一定额度，这里使用估算值
                estimated_usage = len(description) / 1000 if description else 0.1  # 根据响应长度估算
                self._update_quota(self.current_key_info, usage=estimated_usage, success=True)
            
            return {
                "description": description,
                "objects": [],  # Would extract objects from content in a full implementation
                "style": "",    # Would determine style from content
                "success": True
            }
        except Exception as e:
            self.logger.error(f"Qwen analysis failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }


class MinMaxAnalyzer(BaseModel):
    """
    MinMax图像分析模型
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key, ModelType.MINMAX)  # 使用API池管理
        self.base_url = "https://api.minimaxi.com/v1"
        self.current_key_info = None
        try:
            import requests
            self.requests = requests
        except ImportError:
            self.requests = None
            self.logger.warning("Requests library not found. MinMax functionality will be disabled.")
    
    def process(self, image_path: str, prompt: str = "Please describe this image in detail.") -> Dict[str, Any]:
        """
        使用MinMax分析图像内容
        
        Args:
            image_path: 图像文件路径
            prompt: 分析提示词
            
        Returns:
            包含分析结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.MINMAX, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": "No available API keys in pool"
                }
            effective_api_key = key_info.key
            self.current_key_info = key_info
        else:
            effective_api_key = self.api_key
        
        if not self.requests or not effective_api_key:
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": "Requests library or API key not available"
            }
        
        try:
            import base64
            
            # 读取并编码图片
            with open(image_path, "rb") as image_file:
                encoded_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            headers = {
                "Authorization": f"Bearer {effective_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "abab5.5-chat",  # 假设的模型名称，实际需根据MinMax API调整
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{encoded_image}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ],
                "stream": False
            }
            
            response = self.requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                description = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                # 更新额度使用
                if self.current_key_info:
                    # 假设每次调用消耗一定额度，这里使用估算值
                    estimated_usage = len(description) / 1000 if description else 0.1  # 根据响应长度估算
                    self._update_quota(self.current_key_info, usage=estimated_usage, success=True)
                
                return {
                    "description": description,
                    "objects": [],
                    "style": "",
                    "success": True
                }
            else:
                # 更新额度使用（失败情况下）
                if self.current_key_info:
                    self._update_quota(self.current_key_info, usage=0, success=False)
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": f"MinMax API returned status {response.status_code}: {response.text}",
                    "success": False
                }
        except Exception as e:
            self.logger.error(f"MinMax analysis failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }


class KimiAnalyzer(BaseModel):
    """
    Kimi图像分析模型 (月之暗面)
    """
    
    def __init__(self, api_key: Optional[str] = None):
        super().__init__(api_key, ModelType.KIMI)  # 使用API池管理
        self.base_url = "https://api.kimi.com/v1"  # 假设的API地址，实际需根据Kimi API调整
        self.current_key_info = None
        try:
            import requests
            self.requests = requests
        except ImportError:
            self.requests = None
            self.logger.warning("Requests library not found. Kimi functionality will be disabled.")
    
    def process(self, image_path: str, prompt: str = "Please describe this image in detail.") -> Dict[str, Any]:
        """
        使用Kimi分析图像内容
        
        Args:
            image_path: 图像文件路径
            prompt: 分析提示词
            
        Returns:
            包含分析结果的字典
        """
        # 如果使用API池，获取当前可用的密钥
        if self.use_api_pool:
            key_info = self.pool_manager.get_key(ModelType.KIMI, strategy="round_robin")
            if not key_info or not self.pool_manager.check_quota(key_info):
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": "No available API keys in pool"
                }
            effective_api_key = key_info.key
            self.current_key_info = key_info
        else:
            effective_api_key = self.api_key
        
        if not self.requests or not effective_api_key:
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": "Requests library or API key not available"
            }
        
        try:
            import base64
            
            # 读取并编码图片
            with open(image_path, "rb") as image_file:
                encoded_image = base64.b64encode(image_file.read()).decode('utf-8')
            
            headers = {
                "Authorization": f"Bearer {effective_api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "kimi-large",  # 假设的模型名称，实际需根据Kimi API调整
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{encoded_image}"
                                }
                            },
                            {
                                "type": "text",
                                "text": prompt
                            }
                        ]
                    }
                ]
            }
            
            response = self.requests.post(
                f"{self.base_url}/chat/completions",  # 假设的端点，实际需根据Kimi API调整
                headers=headers,
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                description = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                
                # 更新额度使用
                if self.current_key_info:
                    # 假设每次调用消耗一定额度，这里使用估算值
                    estimated_usage = len(description) / 1000 if description else 0.1  # 根据响应长度估算
                    self._update_quota(self.current_key_info, usage=estimated_usage, success=True)
                
                return {
                    "description": description,
                    "objects": [],
                    "style": "",
                    "success": True
                }
            else:
                # 更新额度使用（失败情况下）
                if self.current_key_info:
                    self._update_quota(self.current_key_info, usage=0, success=False)
                return {
                    "description": "",
                    "objects": [],
                    "style": "",
                    "error": f"Kimi API returned status {response.status_code}: {response.text}",
                    "success": False
                }
        except Exception as e:
            self.logger.error(f"Kimi analysis failed: {str(e)}")
            # 更新额度使用（失败情况下）
            if self.current_key_info:
                self._update_quota(self.current_key_info, usage=0, success=False)
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }