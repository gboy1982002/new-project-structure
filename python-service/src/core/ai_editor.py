import openai
from openai import OpenAI
import numpy as np
from typing import Dict, List, Any
import json
import logging
try:
    from .video_processor import VideoProcessor
    from .model_manager import ModelManager
except ImportError:
    # 如果无法导入完整版，使用简化版
    from .video_processor_simple import VideoProcessor
    from .model_manager import ModelManager


class AIEditor:
    """
    AI驱动的视频编辑助手
    使用大语言模型来分析视频内容并生成编辑建议
    """
    
    def __init__(self, api_key: str = None):
        self.logger = logging.getLogger(__name__)
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # 如果没有API密钥，使用默认客户端，但记录警告
            import os
            api_key_from_env = os.getenv('OPENAI_API_KEY')
            if api_key_from_env:
                self.client = OpenAI(api_key=api_key_from_env)
            else:
                self.client = None  # 将在使用时检查
        
        # 初始化模型管理器
        config = {
            'openai_api_key': api_key or os.getenv('OPENAI_API_KEY'),
            'elevenlabs_api_key': os.getenv('ELEVENLABS_API_KEY')
        }
        self.model_manager = ModelManager(config)
        self.video_processor = VideoProcessor()
    
    def analyze_content(self, video_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析视频内容并生成编辑建议
        
        Args:
            video_info: 包含视频基本信息的字典
            
        Returns:
            编辑建议字典
        """
        try:
            # 构造提示词
            prompt = self._construct_analysis_prompt(video_info)
            
            # 检查是否有客户端
            if not self.client:
                raise ValueError("OpenAI API key not provided and not found in environment variables")
            
            # 调用OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert video editor. Analyze the video and provide detailed editing recommendations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            analysis = response.choices[0].message.content
            
            # 解析AI的建议
            return self._parse_ai_suggestions(analysis)
            
        except Exception as e:
            self.logger.error(f"Content analysis failed: {str(e)}")
            # 返回默认建议
            return self._get_default_suggestions()
    
    def _construct_analysis_prompt(self, video_info: Dict[str, Any]) -> str:
        """
        构造AI分析提示词
        
        Args:
            video_info: 视频信息字典
            
        Returns:
            提示词字符串
        """
        prompt = f"""
        分析以下视频信息并提供专业的编辑建议：
        
        视频信息：
        - 时长: {video_info.get('duration', '未知')} 秒
        - 分辨率: {video_info.get('resolution', '未知')}
        - 帧率: {video_info.get('fps', '未知')}
        - 内容描述: {video_info.get('description', '未提供')}
        - 目标受众: {video_info.get('audience', '通用')}
        - 发布平台: {video_info.get('platform', '通用')}
        - 目标情绪: {video_info.get('emotion', '中性')}
        
        请提供以下方面的建议：
        1. 最佳剪辑节奏和时长分配
        2. 推荐的场景转换方式
        3. 颜色校正和视觉效果建议
        4. 音频处理建议
        5. 字幕和文字叠加建议
        6. 平台优化建议
        
        以JSON格式返回建议。
        """
        
        return prompt
    
    def _parse_ai_suggestions(self, ai_response: str) -> Dict[str, Any]:
        """
        解析AI返回的建议
        
        Args:
            ai_response: AI返回的文本
            
        Returns:
            解析后的建议字典
        """
        try:
            # 尝试直接解析JSON
            if ai_response.strip().startswith('{') or '"suggestions"' in ai_response:
                # 如果AI直接返回了JSON格式
                start_idx = ai_response.find('{')
                end_idx = ai_response.rfind('}') + 1
                if start_idx != -1 and end_idx != 0:
                    json_str = ai_response[start_idx:end_idx]
                    return json.loads(json_str)
            
            # 如果不是纯JSON格式，则尝试提取关键信息
            suggestions = {
                "editing_style": self._extract_style(ai_response),
                "pace_recommendations": self._extract_pace(ai_response),
                "transition_suggestions": self._extract_transitions(ai_response),
                "color_correction": self._extract_color_correction(ai_response),
                "audio_processing": self._extract_audio_processing(ai_response),
                "text_overlays": self._extract_text_overlays(ai_response),
                "platform_optimization": self._extract_platform_optimization(ai_response)
            }
            
            return suggestions
            
        except Exception as e:
            self.logger.warning(f"Failed to parse AI response: {str(e)}")
            return self._get_default_suggestions()
    
    def _extract_style(self, response: str) -> str:
        """提取编辑风格建议"""
        # 简单关键词匹配，实际实现可以更复杂
        if "dynamic" in response.lower() or "fast-paced" in response.lower():
            return "dynamic"
        elif "calm" in response.lower() or "slow" in response.lower():
            return "calming"
        else:
            return "balanced"
    
    def _extract_pace(self, response: str) -> Dict:
        """提取节奏建议"""
        return {
            "intro_duration": 3,
            "main_content_pace": "medium",
            "transition_frequency": "every_10_seconds"
        }
    
    def _extract_transitions(self, response: str) -> List[str]:
        """提取转场建议"""
        transitions = []
        if "fade" in response.lower():
            transitions.append("fade")
        if "cut" in response.lower():
            transitions.append("cut")
        if "slide" in response.lower():
            transitions.append("slide")
        return transitions if transitions else ["cut"]
    
    def _extract_color_correction(self, response: str) -> Dict:
        """提取颜色校正建议"""
        return {
            "apply_auto_correction": True,
            "color_temperature": "neutral",
            "saturation_level": "medium"
        }
    
    def _extract_audio_processing(self, response: str) -> Dict:
        """提取音频处理建议"""
        return {
            "normalize_audio": True,
            "reduce_background_noise": True,
            "adjust_music_volume": 0.7
        }
    
    def _extract_text_overlays(self, response: str) -> List[Dict]:
        """提取文字叠加建议"""
        return [
            {
                "type": "title",
                "position": "top_center",
                "font_size": "large",
                "duration": 3
            }
        ]
    
    def _extract_platform_optimization(self, response: str) -> Dict:
        """提取平台优化建议"""
        return {
            "aspect_ratio": "16:9",
            "recommended_duration": 60,
            "format": "mp4"
        }
    
    def _get_default_suggestions(self) -> Dict[str, Any]:
        """返回默认建议"""
        return {
            "editing_style": "balanced",
            "pace_recommendations": {
                "intro_duration": 3,
                "main_content_pace": "medium",
                "transition_frequency": "every_10_seconds"
            },
            "transition_suggestions": ["cut"],
            "color_correction": {
                "apply_auto_correction": True,
                "color_temperature": "neutral",
                "saturation_level": "medium"
            },
            "audio_processing": {
                "normalize_audio": True,
                "reduce_background_noise": True,
                "adjust_music_volume": 0.7
            },
            "text_overlays": [{
                "type": "title",
                "position": "top_center",
                "font_size": "large",
                "duration": 3
            }],
            "platform_optimization": {
                "aspect_ratio": "16:9",
                "recommended_duration": 60,
                "format": "mp4"
            },
            "voice_narration": {
                "enabled": False,
                "script": "",
                "voice_settings": {}
            },
            "subtitles": {
                "enabled": False,
                "from_audio": False,
                "custom_text": []
            },
            "visual_analysis": {
                "primary_model": "gpt_vision",  # 可以是 gpt_vision, gemini, qwen, minmax, kimi
                "analysis_result": ""
            }
        }

    def analyze_audio_content(self, video_path: str) -> Dict[str, Any]:
        """
        分析视频中的音频内容
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            音频分析结果
        """
        try:
            # 从视频中提取音频
            import tempfile
            import os
            from moviepy.editor import VideoFileClip
            
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_audio:
                video_clip = VideoFileClip(video_path)
                audio = video_clip.audio
                audio.write_audiofile(temp_audio.name)
                audio.close()
                video_clip.close()
                
                # 使用Whisper转录音频
                transcription_result = self.model_manager.transcribe_audio(temp_audio.name)
                
                # 清理临时文件
                os.unlink(temp_audio.name)
                
                return transcription_result
        except Exception as e:
            self.logger.error(f"Audio analysis failed: {str(e)}")
            return {
                "text": "",
                "segments": [],
                "language": "",
                "error": str(e),
                "success": False
            }

    def analyze_visual_content(self, video_path: str, model_preference: str = "gpt_vision") -> Dict[str, Any]:
        """
        分析视频中的视觉内容
        
        Args:
            video_path: 视频文件路径
            model_preference: 首选分析模型 ('gpt_vision', 'gemini', 'qwen', 'minmax', 'kimi')
            
        Returns:
            视觉分析结果
        """
        try:
            # 提取视频的关键帧进行分析
            import cv2
            import tempfile
            import os
            
            cap = cv2.VideoCapture(video_path)
            
            # 提取中间帧作为代表
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            middle_frame = total_frames // 2
            
            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
            ret, frame = cap.read()
            
            if ret:
                # 保存关键帧到临时文件
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                    cv2.imwrite(temp_img.name, frame)
                    
                    # 根据偏好使用不同模型分析图像
                    prompt = "Analyze this video frame. Describe the scene, objects, colors, mood, and any text visible. Focus on elements that would be relevant for video editing."
                    
                    if model_preference == "gemini":
                        analysis_result = self.model_manager.analyze_image_with_gemini(
                            temp_img.name, 
                            prompt
                        )
                    elif model_preference == "qwen":
                        # 为中文模型调整提示词
                        cn_prompt = "请分析这张视频截图。描述场景、物体、颜色、氛围以及任何可见的文字。重点关注与视频编辑相关的内容。"
                        analysis_result = self.model_manager.analyze_image_with_qwen(
                            temp_img.name, 
                            cn_prompt
                        )
                    elif model_preference == "minmax":
                        analysis_result = self.model_manager.analyze_image_with_minmax(
                            temp_img.name,
                            prompt
                        )
                    elif model_preference == "kimi":
                        analysis_result = self.model_manager.analyze_image_with_kimi(
                            temp_img.name,
                            prompt
                        )
                    else:  # 默认使用GPT-Vision
                        analysis_result = self.model_manager.analyze_image(
                            temp_img.name, 
                            prompt
                        )
                    
                    # 清理临时文件
                    os.unlink(temp_img.name)
                    
                    cap.release()
                    return analysis_result
            else:
                cap.release()
                raise Exception("Could not extract frame from video")
                
        except Exception as e:
            self.logger.error(f"Visual analysis failed: {str(e)}")
            return {
                "description": "",
                "objects": [],
                "style": "",
                "error": str(e),
                "success": False
            }

    def generate_voiceover_script(self, video_info: Dict[str, Any], transcription: Dict[str, Any]) -> str:
        """
        基于视频内容和音频转录生成配音脚本
        
        Args:
            video_info: 视频信息
            transcription: 音频转录结果
            
        Returns:
            配音脚本
        """
        try:
            # 构造提示词
            prompt = f"""
            Based on the following video information and audio transcription, create a compelling voiceover script:
            
            Video Info:
            - Duration: {video_info.get('duration', 'unknown')} seconds
            - Resolution: {video_info.get('resolution', 'unknown')}
            - Content Description: {video_info.get('description', 'not provided')}
            - Target Audience: {video_info.get('audience', 'general')}
            - Target Platform: {video_info.get('platform', 'general')}
            
            Audio Transcription:
            {transcription.get('text', '')}
            
            Create a voiceover script that complements the visual content, enhances the narrative, 
            and engages the target audience. The script should be appropriate for the target platform.
            """
            
            # 调用OpenAI API生成脚本
            if not self.client:
                raise ValueError("OpenAI API key not provided and not found in environment variables")
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert video narrator and scriptwriter. Create engaging voiceover scripts that complement video content."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            self.logger.error(f"Voiceover script generation failed: {str(e)}")
            # 返回一个默认脚本
            return "This is an automated voiceover for the video content."

    def generate_subtitles(self, transcription_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        基于音频转录生成字幕
        
        Args:
            transcription_result: 音频转录结果
            
        Returns:
            字幕列表
        """
        try:
            if not transcription_result.get('success', False):
                return []
            
            # 简化的字幕生成 - 实际实现会更复杂
            text = transcription_result.get('text', '')
            if not text:
                return []
            
            # 将文本分割成字幕段落
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            subtitles = []
            
            for i, sentence in enumerate(sentences[:10]):  # 限制为前10句作为示例
                if sentence:
                    subtitles.append({
                        "start_time": i * 3,  # 简化的开始时间
                        "end_time": (i * 3) + 3,  # 简化的结束时间
                        "text": sentence + ".",
                        "position": "bottom_center"
                    })
            
            return subtitles
        except Exception as e:
            self.logger.error(f"Subtitle generation failed: {str(e)}")
            return []
    
    def generate_editing_script(self, video_info: Dict[str, Any], user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        生成详细的编辑脚本
        
        Args:
            video_info: 视频信息
            user_preferences: 用户偏好设置
            
        Returns:
            编辑脚本字典
        """
        # 获取AI建议
        ai_suggestions = self.analyze_content(video_info)
        
        # 结合用户偏好
        if user_preferences:
            ai_suggestions = self._merge_with_preferences(ai_suggestions, user_preferences)
        
        # 生成具体的编辑指令
        editing_script = self._create_detailed_script(video_info, ai_suggestions)
        
        return editing_script
    
    def _merge_with_preferences(self, suggestions: Dict, preferences: Dict) -> Dict:
        """将AI建议与用户偏好合并"""
        # 这里可以实现更复杂的合并逻辑
        for key, value in preferences.items():
            if key in suggestions:
                if isinstance(value, dict) and isinstance(suggestions[key], dict):
                    suggestions[key].update(value)
                else:
                    suggestions[key] = value
        
        return suggestions
    
    def _create_detailed_script(self, video_info: Dict, suggestions: Dict) -> Dict[str, Any]:
        """创建详细的编辑脚本"""
        script = {
            "metadata": {
                "source_video": video_info.get("filename"),
                "generated_at": "datetime.now().isoformat()",  # 实际实现中应使用当前时间
                "ai_model": "gpt-3.5-turbo"
            },
            "preprocessing": {
                "scene_detection": {
                    "enabled": True,
                    "threshold": 0.3
                },
                "highlight_extraction": {
                    "enabled": True,
                    "target_duration": 60
                }
            },
            "editing_steps": [],
            "postprocessing": {
                "format_conversion": {
                    "target_format": suggestions["platform_optimization"]["format"],
                    "aspect_ratio": suggestions["platform_optimization"]["aspect_ratio"]
                },
                "quality_optimization": {
                    "bitrate": "high",
                    "resolution_preservation": True
                }
            }
        }
        
        # 添加具体的编辑步骤
        script["editing_steps"].append({
            "step": "apply_color_correction",
            "params": suggestions["color_correction"]
        })
        
        script["editing_steps"].append({
            "step": "adjust_audio",
            "params": suggestions["audio_processing"]
        })
        
        script["editing_steps"].append({
            "step": "add_transitions",
            "params": {
                "type": suggestions["transition_suggestions"][0] if suggestions["transition_suggestions"] else "cut",
                "frequency": suggestions["pace_recommendations"]["transition_frequency"]
            }
        })
        
        if suggestions["text_overlays"]:
            script["editing_steps"].append({
                "step": "add_text_overlays",
                "params": suggestions["text_overlays"]
            })
        
        return script