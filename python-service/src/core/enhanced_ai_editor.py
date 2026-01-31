"""
增强版AI编辑器 - 提供更智能的视频编辑建议
"""
import openai
from openai import OpenAI
import numpy as np
from typing import Dict, List, Any, Optional
import json
import logging
import os
try:
    from ..core.enhanced_video_processor import EnhancedVideoProcessor
except ImportError:
    # 如果增强版视频处理器不可用，回退到基础版本
    from ..core.video_processor import VideoProcessor as EnhancedVideoProcessor
    print("Warning: Using basic video processor instead of enhanced version.")
from ..core.model_manager import ModelManager
from ..core.advanced_analytics import advanced_analytics
from ..core.editing_advisor import editing_advisor
from datetime import datetime


class EnhancedAIEditor:
    """
    增强版AI驱动的视频编辑助手
    使用大语言模型来深度分析视频内容并生成高级编辑建议
    现在集成了高级分析和编辑建议功能
    """
    
    def __init__(self, api_key: str = None):
        self.logger = logging.getLogger(__name__)
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # 如果没有API密钥，使用默认客户端，但记录警告
            api_key_from_env = os.getenv('OPENAI_API_KEY')
            if api_key_from_env:
                self.client = OpenAI(api_key=api_key_from_env)
            else:
                self.client = None  # 将在使用时检查
        
        # 初始化模型管理器
        config = {
            'openai_api_key': api_key or os.getenv('OPENAI_API_KEY'),
            'elevenlabs_api_key': os.getenv('ELEVENLABS_API_KEY'),
            'gemini_api_key': os.getenv('GEMINI_API_KEY'),
            'qwen_api_key': os.getenv('DASHSCOPE_API_KEY'),
            'minmax_api_key': os.getenv('MINMAX_API_KEY'),
            'kimi_api_key': os.getenv('KIMI_API_KEY')
        }
        self.model_manager = ModelManager(config)
        self.video_processor = EnhancedVideoProcessor()
        self.advanced_analytics = advanced_analytics
        self.editing_advisor = editing_advisor
    
    def analyze_content_deep(self, video_path: str, video_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        深度分析视频内容并生成高级编辑建议
        
        Args:
            video_path: 视频文件路径
            video_info: 包含视频基本信息的字典
            
        Returns:
            详细的编辑建议字典
        """
        try:
            # 进行视频构图分析
            composition_analysis = self.video_processor.analyze_video_composition(video_path)
            
            # 进行高级场景检测
            scenes = self.video_processor.detect_advanced_scenes(video_path)
            
            # 构造更详细的提示词
            prompt = self._construct_deep_analysis_prompt(video_info, composition_analysis, scenes)
            
            # 检查是否有客户端
            if not self.client:
                raise ValueError("OpenAI API key not provided and not found in environment variables")
            
            # 调用OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-4-turbo",  # 使用更高级的模型
                messages=[
                    {"role": "system", "content": "You are an expert video editor and cinematographer. Analyze the video deeply and provide sophisticated editing recommendations based on composition, pacing, and storytelling principles."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,  # 稍微增加创造性
                max_tokens=1500,
                response_format={"type": "json_object"}  # 要求JSON格式响应
            )
            
            analysis = response.choices[0].message.content
            
            # 解析AI的建议
            detailed_suggestions = self._parse_detailed_ai_suggestions(analysis)
            
            # 结合视频分析结果
            detailed_suggestions = self._integrate_video_analysis(
                detailed_suggestions, 
                composition_analysis, 
                scenes
            )
            
            return detailed_suggestions
            
        except Exception as e:
            self.logger.error(f"Deep content analysis failed: {str(e)}")
            # 返回默认建议
            return self._get_enhanced_default_suggestions()
    
    def _construct_deep_analysis_prompt(self, video_info: Dict[str, Any], 
                                     composition_analysis: Dict[str, Any], 
                                     scenes: List[Dict]) -> str:
        """
        构造深度AI分析提示词
        
        Args:
            video_info: 视频信息字典
            composition_analysis: 枆图分析结果
            scenes: 场景列表
            
        Returns:
            提示词字符串
        """
        prompt = f"""
        作为专业视频编辑师和电影制作人，请对以下视频进行深度分析并提供高级编辑建议：

        视频基本信息：
        - 时长: {video_info.get('duration', '未知')} 秒
        - 分辨率: {video_info.get('resolution', '未知')}
        - 帧率: {video_info.get('fps', '未知')}
        - 内容描述: {video_info.get('description', '未提供')}
        - 目标受众: {video_info.get('audience', '通用')}
        - 发布平台: {video_info.get('platform', '通用')}
        - 目标情绪: {video_info.get('emotion', '中性')}
        - 文件大小: {video_info.get('size', '未知')} bytes

        视频构图分析：
        - 平均亮度: {composition_analysis.get('avg_brightness', '未知')}
        - 平均对比度: {composition_analysis.get('avg_contrast', '未知')}
        - 运动强度: {composition_analysis.get('motion_intensity', '未知')}
        - 场景类型: {', '.join(composition_analysis.get('scene_types', []))}
        - 关键帧数量: {len(composition_analysis.get('key_frames', []))}

        场景分割信息：
        - 检测到 {len(scenes)} 个场景
        - 平均场景时长: {np.mean([s['duration'] for s in scenes]) if scenes else 0:.2f} 秒
        - 最长场景: {max([s['duration'] for s in scenes]) if scenes else 0:.2f} 秒
        - 最短场景: {min([s['duration'] for s in scenes]) if scenes else 0:.2f} 秒

        请提供以下方面的详细建议：
        1. 高级剪辑节奏和叙事结构
        2. 专业的场景转换和过渡效果
        3. 精细的颜色分级和视觉风格
        4. 音频层次和混音建议
        5. 高级字幕和图形设计
        6. 平台特定的优化策略
        7. 特殊效果和滤镜推荐
        8. 视频稳定和质量改进

        以详细的JSON格式返回建议，包含具体的技术参数和创意指导。
        """
        
        return prompt
    
    def _parse_detailed_ai_suggestions(self, ai_response: str) -> Dict[str, Any]:
        """
        解析AI返回的详细建议
        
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
            
            # 如果不是纯JSON格式，则返回基础结构
            return {
                "editing_approach": "standard",
                "narrative_structure": {
                    "three_act_structure": True,
                    "hook_timing": "first_10_percent",
                    "climax_placement": "last_20_percent"
                },
                "pacing_and_rhythm": {
                    "intro_pacing": "slow_to_moderate",
                    "main_content_pacing": "variable_based_on_content",
                    "climax_pacing": "fast",
                    "transition_frequency": "adaptive_to_content"
                },
                "transition_effects": {
                    "primary_transition": "cut",
                    "secondary_transitions": ["fade", "dip_to_black"],
                    "transition_duration_range": [0.2, 0.5],
                    "special_transitions": []
                },
                "color_grading": {
                    "style": "natural_with_enhancement",
                    "temperature_adjustment": "slightly_warm",
                    "saturation_level": "moderate_enhancement",
                    "contrast_enhancement": "shadows_lifted_highlights_controlled",
                    "specific_luts": []
                },
                "audio_mixing": {
                    "dialogue_level": -16,
                    "music_level": -20,
                    "sfx_level": -18,
                    "ambient_sound_level": -25,
                    "compression_applied": True,
                    "eq_recommendations": {
                        "bass": "slight_boost",
                        "midrange": "presence_boost",
                        "treble": "controlled"
                    }
                },
                "text_and_graphics": {
                    "title_animation": "slide_up_with_fade",
                    "lower_third_style": "semi_transparent_background",
                    "font_hierarchy": "sans_serif_primary_with_serif_accents",
                    "color_scheme": "complementary_to_video_colors",
                    "placement_rules": "rule_of_thirds_aligned"
                },
                "platform_optimization": {
                    "format": "h264_mp4",
                    "bitrate_strategy": "variable_bitrate_high_quality",
                    "aspect_ratio_by_platform": {
                        "youtube": "16:9",
                        "instagram_feed": "1:1",
                        "instagram_story": "9:16",
                        "tiktok": "9:16",
                        "twitter": "16:9"
                    },
                    "quality_vs_compression_balance": "quality_heavy"
                },
                "special_effects": {
                    "recommended_effects": ["color_pop", "vignette", "film_grain"],
                    "intensity_levels": {
                        "color_pop": "moderate",
                        "vignette": "subtle",
                        "film_grain": "light"
                    },
                    "timing": "accentuate_emotional_moments"
                },
                "quality_improvements": {
                    "stabilization_needed": True,
                    "noise_reduction_level": "moderate",
                    "sharpness_enhancement": "conservative",
                    "artifact_reduction": True
                }
            }
            
        except Exception as e:
            self.logger.warning(f"Failed to parse detailed AI response: {str(e)}")
            return self._get_enhanced_default_suggestions()
    
    def _integrate_video_analysis(self, suggestions: Dict[str, Any], 
                               composition_analysis: Dict[str, Any], 
                               scenes: List[Dict]) -> Dict[str, Any]:
        """
        将视频分析结果整合到编辑建议中
        
        Args:
            suggestions: 原始建议
            composition_analysis: 构图分析
            scenes: 场景列表
            
        Returns:
            整合后的建议
        """
        enhanced_suggestions = suggestions.copy()
        
        # 根据亮度调整颜色分级建议
        avg_brightness = composition_analysis.get('avg_brightness', 128)
        if avg_brightness > 180:
            enhanced_suggestions['color_grading']['temperature_adjustment'] = 'cool_tones_to_balance_brightness'
        elif avg_brightness < 70:
            enhanced_suggestions['color_grading']['temperature_adjustment'] = 'warm_tones_to_add_depth'
        
        # 根据运动强度调整剪辑节奏
        motion_intensity = composition_analysis.get('motion_intensity', 0)
        if motion_intensity > 50:
            enhanced_suggestions['pacing_and_rhythm']['main_content_pacing'] = 'fast_dynamic'
            enhanced_suggestions['transition_effects']['primary_transition'] = 'quick_cut'
        else:
            enhanced_suggestions['pacing_and_rhythm']['main_content_pacing'] = 'moderate_contemplative'
        
        # 根据场景数量调整转场策略
        num_scenes = len(scenes)
        if num_scenes > 20:  # 场景很多，可能需要更平滑的转场
            enhanced_suggestions['transition_effects']['secondary_transitions'] = ['fade', 'dip_to_color', 'slide']
        elif num_scenes < 5:  # 场景很少，可能需要更明显的转场
            enhanced_suggestions['transition_effects']['secondary_transitions'] = ['wipe', 'iris', 'page_flip']
        
        # 根据场景时长调整节奏
        if scenes:
            avg_scene_duration = np.mean([s['duration'] for s in scenes])
            if avg_scene_duration > 10:  # 长镜头，较慢节奏
                enhanced_suggestions['pacing_and_rhythm']['transition_frequency'] = 'every_15_to_30_seconds'
            else:  # 短镜头，较快节奏
                enhanced_suggestions['pacing_and_rhythm']['transition_frequency'] = 'every_2_to_5_seconds'
        
        # 添加场景相关的特殊建议
        scene_types = composition_analysis.get('scene_types', [])
        if 'action_scene' in scene_types:
            enhanced_suggestions['special_effects']['recommended_effects'].extend(['motion_blur', 'speed_lines'])
            enhanced_suggestions['pacing_and_rhythm']['climax_pacing'] = 'very_fast'
        
        if 'static_scene' in scene_types:
            enhanced_suggestions['special_effects']['recommended_effects'].extend(['ken_burns_effect', 'zoom_in_motion'])
        
        return enhanced_suggestions
    
    def _get_enhanced_default_suggestions(self) -> Dict[str, Any]:
        """返回增强的默认建议"""
        return {
            "editing_approach": "balanced",
            "narrative_structure": {
                "three_act_structure": True,
                "hook_timing": "first_10_percent",
                "climax_placement": "last_20_percent"
            },
            "pacing_and_rhythm": {
                "intro_pacing": "moderate",
                "main_content_pacing": "moderate",
                "climax_pacing": "moderate",
                "transition_frequency": "every_5_seconds"
            },
            "transition_effects": {
                "primary_transition": "cut",
                "secondary_transitions": ["fade"],
                "transition_duration_range": [0.3, 0.3],
                "special_transitions": []
            },
            "color_grading": {
                "style": "natural",
                "temperature_adjustment": "neutral",
                "saturation_level": "moderate",
                "contrast_enhancement": "balanced",
                "specific_luts": []
            },
            "audio_mixing": {
                "dialogue_level": -18,
                "music_level": -20,
                "sfx_level": -18,
                "ambient_sound_level": -25,
                "compression_applied": True,
                "eq_recommendations": {
                    "bass": "flat",
                    "midrange": "flat",
                    "treble": "flat"
                }
            },
            "text_and_graphics": {
                "title_animation": "fade_in_out",
                "lower_third_style": "simple_text_box",
                "font_hierarchy": "consistent_font_family",
                "color_scheme": "high_contrast",
                "placement_rules": "safe_areas_respected"
            },
            "platform_optimization": {
                "format": "mp4",
                "bitrate_strategy": "standard_quality",
                "aspect_ratio_by_platform": {
                    "youtube": "16:9",
                    "instagram_feed": "1:1",
                    "instagram_story": "9:16",
                    "tiktok": "9:16",
                    "twitter": "16:9"
                },
                "quality_vs_compression_balance": "balanced"
            },
            "special_effects": {
                "recommended_effects": ["basic_color_correction"],
                "intensity_levels": {
                    "color_pop": "none",
                    "vignette": "none",
                    "film_grain": "none"
                },
                "timing": "minimal"
            },
            "quality_improvements": {
                "stabilization_needed": False,
                "noise_reduction_level": "light",
                "sharpness_enhancement": "none",
                "artifact_reduction": False
            },
            "ai_model_used": "gpt-4-turbo",
            "analysis_timestamp": datetime.now().isoformat(),
            "confidence_level": 0.8
        }

    def generate_advanced_editing_script(self, video_path: str, video_info: Dict[str, Any], 
                                       user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        生成高级编辑脚本
        
        Args:
            video_path: 视频文件路径
            video_info: 视频信息
            user_preferences: 用户偏好设置
            
        Returns:
            高级编辑脚本字典
        """
        # 获取深度AI建议
        ai_suggestions = self.analyze_content_deep(video_path, video_info)
        
        # 结合用户偏好
        if user_preferences:
            ai_suggestions = self._merge_with_preferences(ai_suggestions, user_preferences)
        
        # 生成具体的高级编辑指令
        advanced_script = self._create_advanced_script(video_path, video_info, ai_suggestions)
        
        return advanced_script
    
    def _merge_with_preferences(self, suggestions: Dict, preferences: Dict) -> Dict:
        """将AI建议与用户偏好合并"""
        # 深度合并字典
        def deep_merge(base_dict, update_dict):
            result = base_dict.copy()
            for key, value in update_dict.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        return deep_merge(suggestions, preferences)
    
    def _create_advanced_script(self, video_path: str, video_info: Dict, suggestions: Dict) -> Dict[str, Any]:
        """创建高级编辑脚本"""
        # 首先进行视频分析
        composition_analysis = self.video_processor.analyze_video_composition(video_path)
        scenes = self.video_processor.detect_advanced_scenes(video_path)
        
        script = {
            "metadata": {
                "source_video": video_info.get("filename"),
                "generated_at": datetime.now().isoformat(),
                "ai_model": suggestions.get("ai_model_used", "gpt-4-turbo"),
                "confidence_level": suggestions.get("confidence_level", 0.8),
                "video_analysis": {
                    "total_scenes": len(scenes),
                    "avg_scene_duration": np.mean([s['duration'] for s in scenes]) if scenes else 0,
                    "brightness_level": composition_analysis.get('avg_brightness', 'unknown'),
                    "motion_level": composition_analysis.get('motion_intensity', 'unknown')
                }
            },
            "preprocessing": {
                "scene_detection": {
                    "enabled": True,
                    "method": "content_aware",
                    "scenes_detected": len(scenes),
                    "scene_data": scenes
                },
                "content_analysis": {
                    "brightness_adjustment_needed": self._needs_brightness_adjustment(composition_analysis),
                    "stabilization_needed": suggestions['quality_improvements']['stabilization_needed'],
                    "noise_reduction_level": suggestions['quality_improvements']['noise_reduction_level']
                },
                "highlight_extraction": {
                    "enabled": True,
                    "method": "multi_criteria",
                    "criteria": ["motion", "faces", "brightness_changes", "color_changes"],
                    "target_duration": min(60, video_info.get('duration', 60) * 0.3)  # 最多提取30%的时长作为亮点
                }
            },
            "editing_pipeline": [
                {
                    "stage": "initial_processing",
                    "operations": self._get_initial_operations(suggestions)
                },
                {
                    "stage": "color_correction",
                    "operations": self._get_color_correction_operations(suggestions)
                },
                {
                    "stage": "audio_processing",
                    "operations": self._get_audio_operations(suggestions)
                },
                {
                    "stage": "transitions",
                    "operations": self._get_transition_operations(suggestions)
                },
                {
                    "stage": "effects_application",
                    "operations": self._get_effects_operations(suggestions)
                },
                {
                    "stage": "text_overlay",
                    "operations": self._get_text_operations(suggestions)
                }
            ],
            "postprocessing": {
                "format_conversion": {
                    "target_format": suggestions["platform_optimization"]["format"],
                    "aspect_ratio": suggestions["platform_optimization"]["aspect_ratio_by_platform"].get(
                        video_info.get('platform', 'youtube'), '16:9'
                    ),
                    "bitrate_strategy": suggestions["platform_optimization"]["bitrate_strategy"]
                },
                "quality_optimization": {
                    "stabilization_applied": suggestions['quality_improvements']['stabilization_needed'],
                    "artifact_reduction_applied": suggestions['quality_improvements']['artifact_reduction'],
                    "final_resolution_check": True
                }
            },
            "quality_assurance": {
                "validation_checks": [
                    "audio_video_sync",
                    "color_consistency",
                    "transition_smoothness",
                    "text_readability"
                ],
                "automated_testing": True
            }
        }
        
        return script
    
    def _needs_brightness_adjustment(self, composition_analysis: Dict) -> bool:
        """判断是否需要亮度调整"""
        avg_brightness = composition_analysis.get('avg_brightness', 128)
        return avg_brightness < 80 or avg_brightness > 180
    
    def _get_initial_operations(self, suggestions: Dict) -> List[Dict]:
        """获取初始处理操作"""
        operations = []
        
        # 添加视频稳定操作（如果需要）
        if suggestions['quality_improvements']['stabilization_needed']:
            operations.append({
                "operation": "stabilize_video",
                "parameters": {
                    "algorithm": "advanced_stabilization",
                    "smoothing_factor": 0.8
                }
            })
        
        # 添加降噪操作
        noise_level = suggestions['quality_improvements']['noise_reduction_level']
        if noise_level != 'none':
            operations.append({
                "operation": "reduce_noise",
                "parameters": {
                    "method": "wavelet_denoising" if noise_level == 'heavy' else 'gaussian_blur',
                    "intensity": noise_level
                }
            })
        
        return operations
    
    def _get_color_correction_operations(self, suggestions: Dict) -> List[Dict]:
        """获取颜色校正操作"""
        operations = []
        
        color_settings = suggestions['color_grading']
        operations.append({
            "operation": "color_correction",
            "parameters": {
                "temperature": color_settings['temperature_adjustment'],
                "saturation": color_settings['saturation_level'],
                "contrast": color_settings['contrast_enhancement'],
                "lut_filter": color_settings['specific_luts'][0] if color_settings['specific_luts'] else None
            }
        })
        
        return operations
    
    def _get_audio_operations(self, suggestions: Dict) -> List[Dict]:
        """获取音频处理操作"""
        operations = []
        
        audio_settings = suggestions['audio_mixing']
        operations.append({
            "operation": "audio_mixing",
            "parameters": {
                "dialogue_level": audio_settings['dialogue_level'],
                "music_level": audio_settings['music_level'],
                "sfx_level": audio_settings['sfx_level'],
                "apply_compression": audio_settings['compression_applied'],
                "eq_settings": audio_settings['eq_recommendations']
            }
        })
        
        return operations
    
    def _get_transition_operations(self, suggestions: Dict) -> List[Dict]:
        """获取转场操作"""
        operations = []
        
        transition_settings = suggestions['transition_effects']
        operations.append({
            "operation": "apply_transitions",
            "parameters": {
                "primary_transition": transition_settings['primary_transition'],
                "secondary_transitions": transition_settings['secondary_transitions'],
                "duration_range": transition_settings['transition_duration_range'],
                "special_transitions": transition_settings['special_transitions']
            }
        })
        
        return operations
    
    def _get_effects_operations(self, suggestions: Dict) -> List[Dict]:
        """获取特效操作"""
        operations = []
        
        effects_settings = suggestions['special_effects']
        if effects_settings['recommended_effects']:
            operations.append({
                "operation": "apply_special_effects",
                "parameters": {
                    "effects_list": effects_settings['recommended_effects'],
                    "intensity_levels": effects_settings['intensity_levels'],
                    "application_timing": effects_settings['timing']
                }
            })
        
        return operations
    
    def _get_text_operations(self, suggestions: Dict) -> List[Dict]:
        """获取文字处理操作"""
        operations = []
        
        text_settings = suggestions['text_and_graphics']
        operations.append({
            "operation": "setup_text_elements",
            "parameters": {
                "title_animation": text_settings['title_animation'],
                "lower_third_style": text_settings['lower_third_style'],
                "font_hierarchy": text_settings['font_hierarchy'],
                "color_scheme": text_settings['color_scheme'],
                "placement_rules": text_settings['placement_rules']
            }
        })
        
        return operations

    def analyze_comprehensive_content(self, video_path: str, model_preferences: List[str] = None) -> Dict[str, Any]:
        """
        全面分析视频内容，结合传统分析和多模型AI分析
        
        Args:
            video_path: 视频文件路径
            model_preferences: 模型偏好列表 ['gpt_vision', 'gemini', 'qwen', 'minmax', 'kimi']
            
        Returns:
            综合分析结果
        """
        if model_preferences is None:
            model_preferences = ['gpt_vision', 'gemini', 'qwen']  # 默认使用这三个模型
        
        # 执行传统高级分析
        traditional_analysis = self.advanced_analytics.analyze_video(video_path)
        
        # 执行多模型AI分析
        ai_analysis = self._analyze_multi_model_content(video_path, model_preferences)
        
        # 融合两种分析结果
        fused_result = self._fuse_traditional_and_ai_analysis(traditional_analysis, ai_analysis)
        
        # 生成编辑建议
        editing_suggestions = self.editing_advisor.generate_suggestions(fused_result)
        fused_result['editing_suggestions'] = [
            {
                'type': suggestion.edit_type.value,
                'priority': suggestion.priority.value,
                'description': suggestion.description,
                'start_time': suggestion.start_time,
                'end_time': suggestion.end_time,
                'parameters': suggestion.parameters,
                'impact_score': suggestion.impact_score,
                'reason': suggestion.reason
            }
            for suggestion in editing_suggestions
        ]
        
        # 生成最优编辑策略
        editing_strategy = self.editing_advisor.get_optimal_editing_strategy(fused_result)
        fused_result['editing_strategy'] = editing_strategy
        
        return fused_result

    def _analyze_multi_model_content(self, video_path: str, model_preferences: List[str]) -> Dict[str, Any]:
        """
        使用多个AI模型分析视频内容（内部方法）
        
        Args:
            video_path: 视频文件路径
            model_preferences: 模型偏好列表
            
        Returns:
            多模型分析结果
        """
        analysis_results = {}
        
        for model_pref in model_preferences:
            try:
                if model_pref == 'gemini':
                    # 提取关键帧进行分析
                    import cv2
                    cap = cv2.VideoCapture(video_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    middle_frame = total_frames // 2
                    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret:
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                            cv2.imwrite(temp_img.name, frame)
                            prompt = "请详细分析这张图片的内容，包括场景、人物、物体、颜色、构图、光线和氛围。特别关注对视频编辑有价值的信息。"
                            result = self.model_manager.analyze_image_with_gemini(temp_img.name, prompt)
                            analysis_results['gemini'] = result
                            os.unlink(temp_img.name)
                
                elif model_pref == 'qwen':
                    # 提取关键帧进行分析
                    import cv2
                    cap = cv2.VideoCapture(video_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    middle_frame = total_frames // 2
                    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret:
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                            cv2.imwrite(temp_img.name, frame)
                            prompt = "请详细分析这张图片的内容，包括场景、人物、物体、颜色、构图、光线和氛围。特别关注对视频编辑有价值的信息。"
                            result = self.model_manager.analyze_image_with_qwen(temp_img.name, prompt)
                            analysis_results['qwen'] = result
                            os.unlink(temp_img.name)
                
                elif model_pref == 'minmax':
                    # 提取关键帧进行分析
                    import cv2
                    cap = cv2.VideoCapture(video_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    middle_frame = total_frames // 2
                    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret:
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                            cv2.imwrite(temp_img.name, frame)
                            prompt = "Please analyze the content of this image in detail, including scenes, people, objects, colors, composition, lighting, and atmosphere. Pay special attention to information valuable for video editing."
                            result = self.model_manager.analyze_image_with_minmax(temp_img.name, prompt)
                            analysis_results['minmax'] = result
                            os.unlink(temp_img.name)
                
                elif model_pref == 'kimi':
                    # 提取关键帧进行分析
                    import cv2
                    cap = cv2.VideoCapture(video_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    middle_frame = total_frames // 2
                    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret:
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                            cv2.imwrite(temp_img.name, frame)
                            prompt = "Please analyze the content of this image in detail, including scenes, people, objects, colors, composition, lighting, and atmosphere. Pay special attention to information valuable for video editing."
                            result = self.model_manager.analyze_image_with_kimi(temp_img.name, prompt)
                            analysis_results['kimi'] = result
                            os.unlink(temp_img.name)
                
                else:  # 默认使用GPT-Vision
                    # 提取关键帧进行分析
                    import cv2
                    cap = cv2.VideoCapture(video_path)
                    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    middle_frame = total_frames // 2
                    cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret:
                        import tempfile
                        import os
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as temp_img:
                            cv2.imwrite(temp_img.name, frame)
                            prompt = "Analyze this image in detail, including scenes, people, objects, colors, composition, lighting, and atmosphere. Pay special attention to information valuable for video editing."
                            result = self.model_manager.analyze_image(temp_img.name, prompt)
                            analysis_results['gpt_vision'] = result
                            os.unlink(temp_img.name)
                            
            except Exception as e:
                self.logger.error(f"Analysis with {model_pref} failed: {str(e)}")
                analysis_results[model_pref] = {
                    "error": str(e),
                    "success": False
                }
        
        # 综合所有模型的结果
        synthesis_prompt = self._create_synthesis_prompt(analysis_results)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo",
                messages=[
                    {"role": "system", "content": "You are a video analysis expert. Synthesize multiple AI analysis results into a comprehensive report for video editing purposes."},
                    {"role": "user", "content": synthesis_prompt}
                ],
                temperature=0.3,
                max_tokens=1200
            )
            
            synthesized_analysis = response.choices[0].message.content
            
            return {
                "individual_results": analysis_results,
                "synthesized_analysis": synthesized_analysis,
                "recommendations": self._extract_recommendations_from_synthesis(synthesized_analysis)
            }
        except Exception as e:
            self.logger.error(f"Synthesis of multi-model analysis failed: {str(e)}")
            return {
                "individual_results": analysis_results,
                "synthesized_analysis": "Synthesis failed, see individual results",
                "recommendations": {}
            }

    def _fuse_traditional_and_ai_analysis(self, traditional_result: Dict[str, Any], 
                                       ai_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        融合传统分析和AI分析结果
        
        Args:
            traditional_result: 传统分析结果
            ai_result: AI分析结果
            
        Returns:
            融合后的分析结果
        """
        try:
            self.logger.info("Fusing traditional and AI analysis results")
            
            # 创建融合结果
            fused_result = traditional_result.copy()
            
            # 保留AI分析的独特见解
            fused_result['ai_insights'] = ai_result
            
            # 增强推荐部分
            if 'recommendations' in fused_result:
                # 添加AI洞察的推荐
                ai_recommendations = fused_result.get('ai_insights', {}).get('recommendations', [])
                fused_result['recommendations'].extend(ai_recommendations)
            else:
                fused_result['recommendations'] = fused_result.get('ai_insights', {}).get('recommendations', [])
            
            # 添加融合分析的时间戳
            fused_result['fusion_timestamp'] = datetime.now().isoformat()
            
            self.logger.info("Successfully fused traditional and AI analysis results")
            return fused_result
            
        except Exception as e:
            self.logger.error(f"Error fusing analysis results: {str(e)}")
            # 返回传统的分析结果加上错误信息
            traditional_result['fusion_error'] = str(e)
            return traditional_result
    
    def _create_synthesis_prompt(self, analysis_results: Dict) -> str:
        """创建综合分析的提示词"""
        prompt = "以下是多个AI模型对同一视频帧的分析结果，请综合这些信息生成一份全面的视频编辑建议报告：\n\n"
        
        for model, result in analysis_results.items():
            prompt += f"模型 {model} 的分析：\n"
            if result.get('success', True):
                prompt += f"- 描述: {result.get('description', 'N/A')}\n"
                prompt += f"- 检测到的对象: {', '.join(result.get('objects', []))}\n"
                prompt += f"- 风格: {result.get('style', 'N/A')}\n"
            else:
                prompt += f"- 错误: {result.get('error', 'Unknown error')}\n"
            prompt += "\n"
        
        prompt += "请基于以上综合信息，提供以下方面的专业视频编辑建议：\n"
        prompt += "1. 适合的编辑风格和色调\n"
        prompt += "2. 推荐的转场效果\n"
        prompt += "3. 颜色分级建议\n"
        prompt += "4. 特殊效果推荐\n"
        prompt += "5. 构图优化建议\n"
        
        return prompt
    
    def _extract_recommendations_from_synthesis(self, synthesized_text: str) -> Dict[str, Any]:
        """从综合分析中提取建议"""
        # 简单的关键词提取，实际实现可能会更复杂
        recommendations = {
            "editing_style": "balanced",
            "color_treatment": "natural_enhancement",
            "transitions": ["cut", "fade"],
            "special_effects": [],
            "composition_advice": []
        }
        
        text_lower = synthesized_text.lower()
        
        if "dynamic" in text_lower or "energetic" in text_lower:
            recommendations["editing_style"] = "dynamic"
        elif "calm" in text_lower or "peaceful" in text_lower:
            recommendations["editing_style"] = "calming"
        
        if "warm" in text_lower:
            recommendations["color_treatment"] = "warm_enhancement"
        elif "cool" in text_lower:
            recommendations["color_treatment"] = "cool_treatment"
        
        if "motion blur" in text_lower or "blur" in text_lower:
            recommendations["special_effects"].append("motion_blur")
        
        if "portrait" in text_lower or "person" in text_lower:
            recommendations["composition_advice"].append("apply_rule_of_thirds_for_portraits")
        
        return recommendations