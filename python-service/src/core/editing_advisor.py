"""
编辑建议生成器
基于视频分析结果生成专业的编辑建议
"""
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
import logging
from enum import Enum
from .advanced_analytics import AdvancedAnalytics, SceneAnalysis, EngagementMetrics, EmotionalAnalysis


class SuggestionPriority(Enum):
    """建议优先级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EditType(Enum):
    """编辑类型"""
    TRIM = "trim"
    SPEED = "speed"
    TRANSITION = "transition"
    COLOR_CORRECT = "color_correct"
    AUDIO_MIX = "audio_mix"
    FILTER = "filter"
    CUT = "cut"
    ENHANCE = "enhance"
    SPLIT = "split"


@dataclass
class EditSuggestion:
    """编辑建议"""
    edit_type: EditType
    priority: SuggestionPriority
    description: str
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    parameters: Optional[Dict[str, Any]] = None
    impact_score: float = 0.0  # 影响分数，0-1之间
    reason: str = ""


class EditingAdvisor:
    """
    编辑建议生成器
    基于视频分析结果生成专业的编辑建议
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.analytics = AdvancedAnalytics()
    
    def generate_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """
        基于分析结果生成编辑建议
        
        Args:
            analysis_result: 视频分析结果
            
        Returns:
            编辑建议列表
        """
        suggestions = []
        
        try:
            # 基于场景分析的建议
            suggestions.extend(self._generate_scene_based_suggestions(analysis_result))
            
            # 基于参与度分析的建议
            suggestions.extend(self._generate_engagement_based_suggestions(analysis_result))
            
            # 基于情感分析的建议
            suggestions.extend(self._generate_emotion_based_suggestions(analysis_result))
            
            # 基于音频分析的建议
            suggestions.extend(self._generate_audio_based_suggestions(analysis_result))
            
            # 基于亮点识别的建议
            suggestions.extend(self._generate_highlight_based_suggestions(analysis_result))
            
            # 排序建议：按影响分数和优先级排序
            suggestions.sort(key=lambda x: (x.impact_score, self._priority_to_int(x.priority)), reverse=True)
            
            self.logger.info(f"Generated {len(suggestions)} edit suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error generating edit suggestions: {str(e)}")
            return []
    
    def _priority_to_int(self, priority: SuggestionPriority) -> int:
        """将优先级转换为整数值以便排序"""
        priority_map = {
            SuggestionPriority.CRITICAL: 4,
            SuggestionPriority.HIGH: 3,
            SuggestionPriority.MEDIUM: 2,
            SuggestionPriority.LOW: 1
        }
        return priority_map.get(priority, 2)
    
    def _generate_scene_based_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """基于场景分析生成建议"""
        suggestions = []
        scenes = analysis_result.get('scenes', [])
        
        for i, scene in enumerate(scenes):
            scene_analysis = self._dict_to_scene_analysis(scene)
            
            # 低运动强度场景建议
            if scene_analysis.motion_intensity < 0.2:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.TRIM,
                    priority=SuggestionPriority.MEDIUM,
                    description="低运动强度场景，考虑缩短或添加动态元素",
                    start_time=scene_analysis.start_time,
                    end_time=scene_analysis.end_time,
                    parameters={'target_duration_ratio': 0.7},
                    impact_score=0.4,
                    reason="长时间低运动可能让观众感到无聊"
                ))
            
            # 高运动强度场景建议
            if scene_analysis.motion_intensity > 0.7:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.TRANSITION,
                    priority=SuggestionPriority.LOW,
                    description="高运动强度场景，考虑添加动态转场效果",
                    start_time=scene_analysis.start_time,
                    end_time=scene_analysis.end_time,
                    parameters={'transition_type': 'motion_blur'},
                    impact_score=0.3,
                    reason="动态场景适合动感转场"
                ))
            
            # 高人脸数量场景建议
            if scene_analysis.face_count > 3:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.ENHANCE,
                    priority=SuggestionPriority.HIGH,
                    description="多人场景，考虑面部美化或聚焦效果",
                    start_time=scene_analysis.start_time,
                    end_time=scene_analysis.end_time,
                    parameters={'effect': 'face_smooth', 'intensity': 0.6},
                    impact_score=0.6,
                    reason="多人场景需要突出重要人物"
                ))
            
            # 低亮度场景建议
            if scene_analysis.brightness < 0.3:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.COLOR_CORRECT,
                    priority=SuggestionPriority.MEDIUM,
                    description="低亮度场景，建议增加亮度和对比度",
                    start_time=scene_analysis.start_time,
                    end_time=scene_analysis.end_time,
                    parameters={'brightness': 1.3, 'contrast': 1.2},
                    impact_score=0.5,
                    reason="暗淡画面影响观看体验"
                ))
            
            # 高亮度场景建议
            if scene_analysis.brightness > 0.8:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.COLOR_CORRECT,
                    priority=SuggestionPriority.MEDIUM,
                    description="高亮度场景，建议降低曝光避免过曝",
                    start_time=scene_analysis.start_time,
                    end_time=scene_analysis.end_time,
                    parameters={'brightness': 0.9, 'exposure': 0.8},
                    impact_score=0.4,
                    reason="过亮画面损失细节"
                ))
        
        return suggestions
    
    def _generate_engagement_based_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """基于参与度分析生成建议"""
        suggestions = []
        engagement = analysis_result.get('engagement_metrics', {})
        
        # 低参与度段落建议
        if engagement.get('engagement_score', 1.0) < 0.5:
            suggestions.append(EditSuggestion(
                edit_type=EditType.TRIM,
                priority=SuggestionPriority.HIGH,
                description="整体参与度较低，建议精简内容或增加亮点",
                parameters={'aggressive_trim': True},
                impact_score=0.8,
                reason="低参与度影响观众留存"
            ))
        
        # 高参与度持续时间不足建议
        total_duration = analysis_result.get('video_info', {}).get('duration', 1.0)
        high_engagement_duration = engagement.get('high_engagement_duration', 0.0)
        if high_engagement_duration / total_duration < 0.3:
            suggestions.append(EditSuggestion(
                edit_type=EditType.SPEED,
                priority=SuggestionPriority.MEDIUM,
                description="高参与度片段比例偏低，考虑加快非重点段落速度",
                parameters={'speed_up_ratio': 1.5, 'target_ratio': 0.4},
                impact_score=0.7,
                reason="提高高参与度内容占比"
            ))
        
        # 参与度峰值保护建议
        peak_times = engagement.get('peak_engagement_time', [])
        for peak_time in peak_times[:3]:  # 只处理前3个峰值
            suggestions.append(EditSuggestion(
                edit_type=EditType.ENHANCE,
                priority=SuggestionPriority.HIGH,
                description="高参与度峰值区域，建议保持完整性并增强效果",
                start_time=max(0, peak_time - 2.0),
                end_time=min(total_duration, peak_time + 2.0),
                parameters={'preserve_content': True, 'enhance_effects': True},
                impact_score=0.9,
                reason="参与度峰值是观众最感兴趣的部分"
            ))
        
        return suggestions
    
    def _generate_emotion_based_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """基于情感分析生成建议"""
        suggestions = []
        emotion_analysis = analysis_result.get('emotional_analysis', {})
        
        # 主导情感分析建议
        dominant_emotions = emotion_analysis.get('dominant_emotions', [])
        if dominant_emotions:
            primary_emotion, intensity = dominant_emotions[0]
            
            if primary_emotion == 'excitement' and intensity > 0.7:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.FILTER,
                    priority=SuggestionPriority.MEDIUM,
                    description=f"高{primary_emotion}情感场景，建议使用增强活力的滤镜",
                    parameters={'filter_type': 'vibrant', 'intensity': intensity},
                    impact_score=0.6,
                    reason="强化积极情感体验"
                ))
            elif primary_emotion == 'calm' and intensity > 0.6:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.FILTER,
                    priority=SuggestionPriority.MEDIUM,
                    description=f"高{primary_emotion}情感场景，建议使用柔和滤镜",
                    parameters={'filter_type': 'soft', 'intensity': intensity * 0.8},
                    impact_score=0.5,
                    reason="保持情感连贯性"
                ))
            elif primary_emotion == 'tension' and intensity > 0.7:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.TRANSITION,
                    priority=SuggestionPriority.HIGH,
                    description=f"高{primary_emotion}情感场景，建议使用戏剧性转场",
                    parameters={'transition_type': 'dramatic', 'intensity': intensity},
                    impact_score=0.7,
                    reason="强化紧张氛围"
                ))
        
        # 情感弧线建议
        emotional_arcs = emotion_analysis.get('emotional_arcs', [])
        for arc in emotional_arcs:
            if arc.get('peak_emotion', ('', 0))[1] > 0.8:
                suggestions.append(EditSuggestion(
                    edit_type=EditType.ENHANCE,
                    priority=SuggestionPriority.MEDIUM,
                    description=f"强烈情感弧线，建议增强视觉效果",
                    start_time=arc.get('start_time'),
                    end_time=arc.get('end_time'),
                    parameters={'effect_type': 'emotional_boost', 'intensity': arc.get('peak_emotion')[1]},
                    impact_score=0.6,
                    reason="突出情感高潮"
                ))
        
        # 情感复杂度建议
        complexity = emotion_analysis.get('emotional_complexity', 0.0)
        if complexity < 0.3:
            suggestions.append(EditSuggestion(
                edit_type=EditType.ENHANCE,
                priority=SuggestionPriority.LOW,
                description="情感复杂度较低，建议增加情感层次",
                parameters={'add_emotional_depth': True},
                impact_score=0.4,
                reason="丰富情感体验"
            ))
        
        return suggestions
    
    def _generate_audio_based_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """基于音频分析生成建议"""
        suggestions = []
        audio_analysis = analysis_result.get('audio_analysis', {})
        
        # 静音比例过高建议
        silence_ratio = audio_analysis.get('silence_ratio', 0.0)
        if silence_ratio > 0.4:
            suggestions.append(EditSuggestion(
                edit_type=EditType.AUDIO_MIX,
                priority=SuggestionPriority.HIGH,
                description="静音比例过高，建议添加背景音乐或音效",
                parameters={'add_background_music': True, 'volume_ratio': 0.3},
                impact_score=0.7,
                reason="音频缺失影响观看体验"
            ))
        
        # 音量过低建议
        avg_volume = audio_analysis.get('avg_volume', 0.0)
        if avg_volume < 0.1:
            suggestions.append(EditSuggestion(
                edit_type=EditType.AUDIO_MIX,
                priority=SuggestionPriority.MEDIUM,
                description="音频音量过低，建议提升音量",
                parameters={'volume_multiplier': 2.0, 'max_volume': 0.8},
                impact_score=0.5,
                reason="音量不足影响听觉体验"
            ))
        
        # 语音比例建议
        speech_ratio = audio_analysis.get('speech_ratio', 0.0)
        music_ratio = audio_analysis.get('music_ratio', 0.0)
        
        if speech_ratio > 0.7:
            suggestions.append(EditSuggestion(
                edit_type=EditType.AUDIO_MIX,
                priority=SuggestionPriority.LOW,
                description="语音占比较高，考虑添加背景音乐平衡听感",
                parameters={'add_background_music': True, 'music_volume': 0.2},
                impact_score=0.4,
                reason="丰富音频层次"
            ))
        elif music_ratio > 0.7:
            suggestions.append(EditSuggestion(
                edit_type=EditType.AUDIO_MIX,
                priority=SuggestionPriority.LOW,
                description="音乐占比较高，注意不要掩盖重要语音",
                parameters={'balance_speech_music': True},
                impact_score=0.3,
                reason="保持音频平衡"
            ))
        
        # 节拍建议
        tempo = audio_analysis.get('tempo', 0.0)
        if tempo > 120:  # 快节奏音乐
            suggestions.append(EditSuggestion(
                edit_type=EditType.SPEED,
                priority=SuggestionPriority.MEDIUM,
                description="快节奏音乐，建议匹配剪辑节奏",
                parameters={'sync_with_tempo': True, 'target_bpm': tempo},
                impact_score=0.5,
                reason="音画同步提升观感"
            ))
        
        return suggestions
    
    def _generate_highlight_based_suggestions(self, analysis_result: Dict[str, Any]) -> List[EditSuggestion]:
        """基于亮点识别生成建议"""
        suggestions = []
        highlights = analysis_result.get('highlights', [])
        
        for highlight in highlights:
            highlight_type = highlight.get('type', '')
            
            if highlight_type == 'engagement_peak':
                suggestions.append(EditSuggestion(
                    edit_type=EditType.ENHANCE,
                    priority=SuggestionPriority.CRITICAL,
                    description="高参与度峰值，必须保持完整并加强效果",
                    start_time=highlight.get('start_time'),
                    end_time=highlight.get('end_time'),
                    parameters={'preserve_quality': True, 'enhance_visuals': True},
                    impact_score=0.95,
                    reason="这是观众最感兴趣的片段"
                ))
            elif highlight_type == 'high_motion':
                suggestions.append(EditSuggestion(
                    edit_type=EditType.TRANSITION,
                    priority=SuggestionPriority.MEDIUM,
                    description="高运动强度片段，建议使用动态转场",
                    start_time=highlight.get('start_time'),
                    end_time=highlight.get('end_time'),
                    parameters={'transition_type': 'motion_flow'},
                    impact_score=0.6,
                    reason="匹配动态内容的转场"
                ))
            elif highlight_type == 'multiple_faces':
                suggestions.append(EditSuggestion(
                    edit_type=EditType.ENHANCE,
                    priority=SuggestionPriority.HIGH,
                    description="多人同框片段，建议优化构图和面部效果",
                    start_time=highlight.get('start_time'),
                    end_time=highlight.get('end_time'),
                    parameters={'face_enhancement': True, 'layout_optimization': True},
                    impact_score=0.7,
                    reason="多人场景需要特别关注"
                ))
        
        return suggestions
    
    def _dict_to_scene_analysis(self, scene_dict: Dict[str, Any]) -> SceneAnalysis:
        """将场景字典转换为SceneAnalysis对象"""
        return SceneAnalysis(
            start_time=scene_dict.get('start_time', 0.0),
            end_time=scene_dict.get('end_time', 0.0),
            duration=scene_dict.get('duration', 0.0),
            brightness=scene_dict.get('brightness', 0.5),
            motion_intensity=scene_dict.get('motion_intensity', 0.3),
            color_variance=scene_dict.get('color_variance', 0.4),
            face_count=scene_dict.get('face_count', 0),
            object_count=scene_dict.get('object_count', 1),
            audio_energy=scene_dict.get('audio_energy', 0.0),
            speech_detected=scene_dict.get('speech_detected', False),
            music_detected=scene_dict.get('music_detected', False),
            scene_type=scene_dict.get('scene_type', 'unknown')
        )
    
    def apply_suggestions(self, video_path: str, suggestions: List[EditSuggestion]) -> str:
        """
        应用编辑建议到视频
        
        Args:
            video_path: 原始视频路径
            suggestions: 编辑建议列表
            
        Returns:
            处理后视频路径
        """
        # 这里应该实现具体的编辑应用逻辑
        # 由于这是一个复杂的实现，我们先返回一个模拟结果
        self.logger.info(f"Applying {len(suggestions)} suggestions to {video_path}")
        
        # 实际实现中，这里会调用视频编辑函数来应用建议
        # 暂时返回原始路径
        return video_path
    
    def get_optimal_editing_strategy(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        获取最优编辑策略
        
        Args:
            analysis_result: 视频分析结果
            
        Returns:
            编辑策略
        """
        # 基于分析结果确定最适合的编辑策略
        video_duration = analysis_result.get('video_info', {}).get('duration', 60.0)
        engagement_score = analysis_result.get('engagement_metrics', {}).get('engagement_score', 0.5)
        emotional_complexity = analysis_result.get('emotional_analysis', {}).get('emotional_complexity', 0.5)
        
        strategy = {
            'approach': 'balanced',
            'complexity_level': 'medium',
            'focus_areas': [],
            'aggression_level': 'moderate',  # aggressive, moderate, conservative
            'target_duration': None,
            'recommended_effects': [],
            'warnings': []
        }
        
        # 根据视频长度确定策略
        if video_duration > 300:  # 超过5分钟
            strategy['approach'] = 'concise'
            strategy['aggression_level'] = 'moderate'
            strategy['target_duration'] = video_duration * 0.7  # 压缩到70%
            strategy['focus_areas'].append('trimming_long_segments')
        elif video_duration < 30:  # 少于30秒
            strategy['approach'] = 'enhance'
            strategy['aggression_level'] = 'conservative'
            strategy['focus_areas'].append('enhancement_over_trimming')
        
        # 根据参与度确定策略
        if engagement_score < 0.4:
            strategy['approach'] = 'restructure'
            strategy['aggression_level'] = 'aggressive'
            strategy['warnings'].append('Low engagement detected, major restructuring recommended')
        elif engagement_score > 0.8:
            strategy['approach'] = 'preserve'
            strategy['aggression_level'] = 'conservative'
            strategy['warnings'].append('High engagement detected, minimal changes recommended')
        
        # 根据情感复杂度确定策略
        if emotional_complexity > 0.7:
            strategy['complexity_level'] = 'high'
            strategy['recommended_effects'].extend(['color_grading', 'atmospheric_audio'])
        elif emotional_complexity < 0.3:
            strategy['complexity_level'] = 'low'
            strategy['recommended_effects'].extend(['emotional_enhancement', 'dynamic_pacing'])
        
        # 确定焦点领域
        if not strategy['focus_areas']:
            strategy['focus_areas'] = ['balanced_approach']
        
        return strategy


# 全局编辑顾问实例
editing_advisor = EditingAdvisor()