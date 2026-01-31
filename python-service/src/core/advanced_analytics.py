"""
高级分析模块
提供视频内容深度分析、情感识别、观众参与度预测等功能
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
import logging
from datetime import datetime
import json
import os
from collections import defaultdict
from scipy import signal
try:
    from moviepy.editor import VideoFileClip
except ImportError:
    # 在某些安装中，VideoFileClip可能在moviepy顶层
    from moviepy import VideoFileClip
import numpy as np
import os
from datetime import datetime
import logging

# 尝试导入librosa，如果失败则使用stub
try:
    import librosa
except ImportError:
    librosa = None
    from .audio_stub import (
        load_audio_stub as load,
        get_duration_stub as get_duration,
        feature_rms_stub as feature_rms,
        beat_track_stub as beat_track,
        feature_chroma_stft_stub as feature_chroma_stft,
        feature_spectral_centroid_stub as feature_spectral_centroid
    )
    logging.warning("librosa not available, using audio_stub")

logger = logging.getLogger(__name__)


@dataclass
class SceneAnalysis:
    """场景分析结果"""
    start_time: float
    end_time: float
    duration: float
    brightness: float
    motion_intensity: float
    color_variance: float
    face_count: int
    object_count: int
    audio_energy: float
    speech_detected: bool
    music_detected: bool
    scene_type: str  # action, dialogue, scenic, etc.


@dataclass
class EngagementMetrics:
    """参与度指标"""
    peak_engagement_time: List[float]
    average_engagement: float
    engagement_segments: List[Tuple[float, float]]
    high_engagement_duration: float
    low_engagement_duration: float
    engagement_score: float


@dataclass
class EmotionalAnalysis:
    """情感分析结果"""
    dominant_emotions: List[Tuple[str, float]]  # emotion, intensity
    emotional_arcs: List[Dict[str, Any]]
    tension_peaks: List[float]
    calm_periods: List[Tuple[float, float]]
    emotional_complexity: float


class AdvancedAnalytics:
    """
    高级分析类
    提供视频内容的深度分析功能
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # 初始化分析组件
        self.scene_detector = SceneDetector()
        self.engagement_analyzer = EngagementAnalyzer()
        self.emotion_analyzer = EmotionAnalyzer()
        self.audio_analyzer = AudioAnalyzer()
    
    def analyze_video(self, video_path: str) -> Dict[str, Any]:
        """
        对视频进行全面分析
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            包含各种分析结果的字典
        """
        try:
            self.logger.info(f"Starting advanced analysis for {video_path}")
            
            # 获取基本视频信息
            video_info = self._get_video_info(video_path)
            
            # 场景检测和分析
            scenes = self.scene_detector.detect_scenes(video_path)
            
            # 参与度分析
            engagement_metrics = self.engagement_analyzer.analyze_engagement(scenes)
            
            # 情感分析
            emotional_analysis = self.emotion_analyzer.analyze_emotions(scenes)
            
            # 音频分析
            audio_analysis = self.audio_analyzer.analyze_audio(video_path)
            
            # 综合分析结果
            analysis_result = {
                'video_info': video_info,
                'scenes': [self._scene_to_dict(scene) for scene in scenes],
                'engagement_metrics': self._engagement_to_dict(engagement_metrics),
                'emotional_analysis': self._emotion_to_dict(emotional_analysis),
                'audio_analysis': audio_analysis,
                'recommendations': self._generate_recommendations(
                    engagement_metrics, emotional_analysis, audio_analysis
                ),
                'highlights': self._identify_highlights(scenes, engagement_metrics)
            }
            
            self.logger.info(f"Advanced analysis completed for {video_path}")
            return analysis_result
            
        except Exception as e:
            self.logger.error(f"Error during advanced analysis: {str(e)}")
            raise
    
    def _get_video_info(self, video_path: str) -> Dict[str, Any]:
        """获取基本视频信息"""
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            codec = int(cap.get(cv2.CAP_PROP_FOURCC))
            codec_desc = "".join([chr((codec >> 8 * i) & 0xFF) for i in range(4)])
            
            cap.release()
            
            return {
                'duration': duration,
                'fps': fps,
                'frame_count': frame_count,
                'resolution': f"{width}x{height}",
                'width': width,
                'height': height,
                'codec': codec_desc,
                'file_size': os.path.getsize(video_path),
                'analysis_timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error getting video info: {str(e)}")
            return {}
    
    def _scene_to_dict(self, scene: SceneAnalysis) -> Dict[str, Any]:
        """将SceneAnalysis对象转换为字典"""
        return {
            'start_time': scene.start_time,
            'end_time': scene.end_time,
            'duration': scene.duration,
            'brightness': scene.brightness,
            'motion_intensity': scene.motion_intensity,
            'color_variance': scene.color_variance,
            'face_count': scene.face_count,
            'object_count': scene.object_count,
            'audio_energy': scene.audio_energy,
            'speech_detected': scene.speech_detected,
            'music_detected': scene.music_detected,
            'scene_type': scene.scene_type
        }
    
    def _engagement_to_dict(self, engagement: EngagementMetrics) -> Dict[str, Any]:
        """将EngagementMetrics对象转换为字典"""
        return {
            'peak_engagement_time': engagement.peak_engagement_time,
            'average_engagement': engagement.average_engagement,
            'engagement_segments': engagement.engagement_segments,
            'high_engagement_duration': engagement.high_engagement_duration,
            'low_engagement_duration': engagement.low_engagement_duration,
            'engagement_score': engagement.engagement_score
        }
    
    def _emotion_to_dict(self, emotion: EmotionalAnalysis) -> Dict[str, Any]:
        """将EmotionalAnalysis对象转换为字典"""
        return {
            'dominant_emotions': emotion.dominant_emotions,
            'emotional_arcs': emotion.emotional_arcs,
            'tension_peaks': emotion.tension_peaks,
            'calm_periods': emotion.calm_periods,
            'emotional_complexity': emotion.emotional_complexity
        }
    
    def _generate_recommendations(self, engagement: EngagementMetrics, 
                                emotion: EmotionalAnalysis, 
                                audio: Dict[str, Any]) -> List[Dict[str, Any]]:
        """基于分析结果生成编辑建议"""
        recommendations = []
        
        # 基于参与度的建议
        if engagement.engagement_score < 0.5:
            recommendations.append({
                'type': 'engagement',
                'priority': 'high',
                'suggestion': '低参与度段落，建议缩短或添加动态元素',
                'timestamps': engagement.engagement_segments
            })
        
        if engagement.high_engagement_duration / (engagement.high_engagement_duration + engagement.low_engagement_duration) < 0.3:
            recommendations.append({
                'type': 'engagement',
                'priority': 'medium',
                'suggestion': '高参与度片段比例较低，建议优化剪辑节奏',
                'recommended_duration_ratio': 0.4
            })
        
        # 基于情感的建议
        if len(emotion.dominant_emotions) > 0:
            primary_emotion, intensity = emotion.dominant_emotions[0]
            if intensity > 0.7 and primary_emotion in ['excitement', 'surprise']:
                recommendations.append({
                    'type': 'emotion',
                    'priority': 'medium',
                    'suggestion': f'高强度{primary_emotion}情感片段，建议保持完整以维持观众情绪',
                    'emotion_strength': intensity
                })
        
        # 基于音频的建议
        if audio.get('silence_ratio', 0) > 0.3:
            recommendations.append({
                'type': 'audio',
                'priority': 'medium',
                'suggestion': '静音比例过高，建议添加背景音乐或音效',
                'silence_ratio': audio['silence_ratio']
            })
        
        return recommendations
    
    def _identify_highlights(self, scenes: List[SceneAnalysis], 
                           engagement: EngagementMetrics) -> List[Dict[str, Any]]:
        """识别视频亮点"""
        highlights = []
        
        # 基于参与度峰值识别亮点
        for peak_time in engagement.peak_engagement_time[:5]:  # 取前5个峰值
            # 找到对应时间段的场景
            for scene in scenes:
                if scene.start_time <= peak_time <= scene.end_time:
                    highlights.append({
                        'timestamp': peak_time,
                        'start_time': scene.start_time,
                        'end_time': scene.end_time,
                        'type': 'engagement_peak',
                        'score': engagement.engagement_score
                    })
                    break
        
        # 基于运动强度识别亮点
        high_motion_scenes = [s for s in scenes if s.motion_intensity > 0.6]
        for scene in high_motion_scenes[:3]:  # 取前3个高运动场景
            highlights.append({
                'timestamp': (scene.start_time + scene.end_time) / 2,
                'start_time': scene.start_time,
                'end_time': scene.end_time,
                'type': 'high_motion',
                'motion_intensity': scene.motion_intensity
            })
        
        # 基于人脸数量识别亮点
        face_scenes = [s for s in scenes if s.face_count > 0]
        for scene in sorted(face_scenes, key=lambda x: x.face_count, reverse=True)[:3]:
            highlights.append({
                'timestamp': (scene.start_time + scene.end_time) / 2,
                'start_time': scene.start_time,
                'end_time': scene.end_time,
                'type': 'multiple_faces',
                'face_count': scene.face_count
            })
        
        return highlights


class SceneDetector:
    """场景检测器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def detect_scenes(self, video_path: str, threshold: float = 0.3) -> List[SceneAnalysis]:
        """检测视频场景变化"""
        try:
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            prev_frame = None
            scenes = []
            current_scene_start = 0.0
            frame_idx = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                current_time = frame_idx / fps
                
                if prev_frame is not None:
                    # 计算帧间差异
                    diff = cv2.absdiff(prev_frame, frame)
                    change_ratio = np.mean(diff) / 255.0
                    
                    # 检测场景变化
                    if change_ratio > threshold:
                        # 分析当前场景
                        scene_analysis = self._analyze_scene(
                            video_path, current_scene_start, current_time
                        )
                        scenes.append(scene_analysis)
                        
                        # 开始新场景
                        current_scene_start = current_time
                
                prev_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                frame_idx += 1
            
            # 处理最后一个场景
            if current_scene_start < current_time:
                scene_analysis = self._analyze_scene(
                    video_path, current_scene_start, current_time
                )
                scenes.append(scene_analysis)
            
            cap.release()
            return scenes
            
        except Exception as e:
            self.logger.error(f"Error detecting scenes: {str(e)}")
            raise
    
    def _analyze_scene(self, video_path: str, start_time: float, 
                      end_time: float) -> SceneAnalysis:
        """分析单个场景的特征"""
        try:
            # 使用moviepy加载视频片段进行分析
            clip = VideoFileClip(video_path).subclip(start_time, end_time)
            
            # 提取代表性帧进行分析
            representative_frame = clip.get_frame(0)  # 或者取中间帧
            
            # 亮度分析
            brightness = self._calculate_brightness(representative_frame)
            
            # 运动强度分析（简化：使用帧差法）
            motion_intensity = self._estimate_motion_intensity(clip)
            
            # 颜色方差分析
            color_variance = self._calculate_color_variance(representative_frame)
            
            # 人脸检测
            face_count = self._detect_faces(representative_frame)
            
            # 物体检测（简化：基于边缘的检测）
            object_count = self._estimate_objects(representative_frame)
            
            # 音频能量（如果有的话）
            audio_energy = 0.0
            if clip.audio:
                audio_energy = self._calculate_audio_energy(clip.audio)
            
            # 语音和音乐检测（简化）
            speech_detected = audio_energy > 0.3
            music_detected = audio_energy > 0.5 and not speech_detected
            
            # 推断场景类型
            scene_type = self._infer_scene_type(
                motion_intensity, face_count, brightness, audio_energy
            )
            
            clip.close()  # 释放资源
            
            return SceneAnalysis(
                start_time=start_time,
                end_time=end_time,
                duration=end_time - start_time,
                brightness=brightness,
                motion_intensity=motion_intensity,
                color_variance=color_variance,
                face_count=face_count,
                object_count=object_count,
                audio_energy=audio_energy,
                speech_detected=speech_detected,
                music_detected=music_detected,
                scene_type=scene_type
            )
            
        except Exception as e:
            self.logger.error(f"Error analyzing scene: {str(e)}")
            # 返回默认场景分析
            return SceneAnalysis(
                start_time=start_time,
                end_time=end_time,
                duration=end_time - start_time,
                brightness=0.5,
                motion_intensity=0.3,
                color_variance=0.4,
                face_count=0,
                object_count=1,
                audio_energy=0.0,
                speech_detected=False,
                music_detected=False,
                scene_type="unknown"
            )
    
    def _calculate_brightness(self, frame: np.ndarray) -> float:
        """计算帧的平均亮度"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return float(np.mean(gray)) / 255.0
    
    def _estimate_motion_intensity(self, clip) -> float:
        """估计片段的运动强度"""
        try:
            # 简化的运动估计：计算几帧之间的平均差异
            if clip.duration < 2:  # 如果片段太短，只取两端
                start_frame = clip.get_frame(0)
                if clip.duration > 0.5:
                    end_frame = clip.get_frame(min(clip.duration - 0.1, clip.duration))
                    diff = cv2.absdiff(
                        cv2.cvtColor(start_frame, cv2.COLOR_BGR2GRAY),
                        cv2.cvtColor(end_frame, cv2.COLOR_BGR2GRAY)
                    )
                    return float(np.mean(diff)) / 255.0
                else:
                    return 0.1
            else:
                # 取中间部分的帧进行比较
                mid_time = clip.duration / 2
                start_frame = clip.get_frame(0)
                mid_frame = clip.get_frame(mid_time)
                end_frame = clip.get_frame(clip.duration - 0.1)
                
                diff1 = cv2.absdiff(
                    cv2.cvtColor(start_frame, cv2.COLOR_BGR2GRAY),
                    cv2.cvtColor(mid_frame, cv2.COLOR_BGR2GRAY)
                )
                diff2 = cv2.absdiff(
                    cv2.cvtColor(mid_frame, cv2.COLOR_BGR2GRAY),
                    cv2.cvtColor(end_frame, cv2.COLOR_BGR2GRAY)
                )
                
                avg_diff = (np.mean(diff1) + np.mean(diff2)) / 2
                return min(float(avg_diff) / 255.0, 1.0)
        except:
            return 0.3  # 默认值
    
    def _calculate_color_variance(self, frame: np.ndarray) -> float:
        """计算帧的颜色方差"""
        # 计算每个通道的方差，然后取平均
        h, w, c = frame.shape
        variances = []
        for i in range(c):
            channel_var = np.var(frame[:, :, i])
            variances.append(channel_var / (255.0 * 255.0))  # 归一化
        
        return float(sum(variances) / len(variances))
    
    def _detect_faces(self, frame: np.ndarray) -> int:
        """检测帧中的人脸数量"""
        # 使用OpenCV的Haar级联分类器
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        return len(faces)
    
    def _estimate_objects(self, frame: np.ndarray) -> int:
        """估计帧中的物体数量（基于边缘检测）"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        # 过滤掉过小的轮廓
        significant_contours = [c for c in contours if cv2.contourArea(c) > 100]
        return len(significant_contours)
    
    def _calculate_audio_energy(self, audio) -> float:
        """计算音频能量"""
        try:
            # 获取音频数组
            audio_array = audio.to_soundarray()
            if len(audio_array.shape) > 1:
                audio_array = np.mean(audio_array, axis=1)  # 立体声转单声道
            energy = np.sqrt(np.mean(audio_array ** 2))  # RMS能量
            return min(float(energy), 1.0)  # 归一化到[0,1]
        except:
            return 0.0
    
    def _infer_scene_type(self, motion_intensity: float, face_count: int, 
                         brightness: float, audio_energy: float) -> str:
        """推断场景类型"""
        if face_count >= 2:
            return "dialogue" if audio_energy > 0.3 else "group_scene"
        elif motion_intensity > 0.5:
            return "action" if face_count > 0 else "scenic_action"
        elif face_count == 1:
            return "monologue" if audio_energy > 0.3 else "portrait"
        elif brightness < 0.3:
            return "dark_scene"
        else:
            return "scenic"


class EngagementAnalyzer:
    """参与度分析器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def analyze_engagement(self, scenes: List[SceneAnalysis]) -> EngagementMetrics:
        """分析视频的参与度指标"""
        try:
            if not scenes:
                return EngagementMetrics(
                    peak_engagement_time=[],
                    average_engagement=0.0,
                    engagement_segments=[],
                    high_engagement_duration=0.0,
                    low_engagement_duration=0.0,
                    engagement_score=0.0
                )
            
            # 计算每秒的参与度分数
            engagement_scores = []
            timestamps = []
            
            for scene in scenes:
                # 基于多个因素计算参与度分数
                score = (
                    scene.motion_intensity * 0.3 +
                    (scene.face_count / 5.0) * 0.2 +  # 假设最多5个人
                    scene.audio_energy * 0.3 +
                    (1 - abs(scene.brightness - 0.5)) * 0.2  # 中等亮度最佳
                )
                score = min(score, 1.0)  # 限制在[0,1]范围内
                
                # 每个场景中心点的时间戳
                center_time = (scene.start_time + scene.end_time) / 2
                engagement_scores.append(score)
                timestamps.append(center_time)
            
            # 平均参与度
            average_engagement = sum(engagement_scores) / len(engagement_scores) if engagement_scores else 0.0
            
            # 找出参与度峰值
            peak_indices = signal.find_peaks(engagement_scores, height=np.mean(engagement_scores) * 1.2)[0]
            peak_engagement_time = [timestamps[i] for i in peak_indices if i < len(timestamps)]
            
            # 识别高/低参与度段落
            high_engagement_segments = []
            low_engagement_segments = []
            
            for i, score in enumerate(engagement_scores):
                start_time = max(0, timestamps[i] - 1.0)  # 估算段落开始时间
                end_time = min(scenes[-1].end_time, timestamps[i] + 1.0)  # 估算段落结束时间
                
                if score > average_engagement * 1.2:
                    high_engagement_segments.append((start_time, end_time))
                elif score < average_engagement * 0.8:
                    low_engagement_segments.append((start_time, end_time))
            
            # 计算高/低参与度持续时间
            high_engagement_duration = sum(end - start for start, end in high_engagement_segments)
            low_engagement_duration = sum(end - start for start, end in low_engagement_segments)
            
            # 整体参与度评分
            total_duration = scenes[-1].end_time - scenes[0].start_time if scenes else 1.0
            engagement_score = average_engagement * (1 - low_engagement_duration / max(total_duration, 1))
            
            return EngagementMetrics(
                peak_engagement_time=peak_engagement_time,
                average_engagement=average_engagement,
                engagement_segments=high_engagement_segments,  # 返回高参与度段落
                high_engagement_duration=high_engagement_duration,
                low_engagement_duration=low_engagement_duration,
                engagement_score=engagement_score
            )
            
        except Exception as e:
            self.logger.error(f"Error analyzing engagement: {str(e)}")
            # 返回默认值
            return EngagementMetrics(
                peak_engagement_time=[],
                average_engagement=0.5,
                engagement_segments=[],
                high_engagement_duration=0.0,
                low_engagement_duration=0.0,
                engagement_score=0.5
            )


class EmotionAnalyzer:
    """情感分析器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # 简化的预定义情感模型
        self.emotion_keywords = {
            'excitement': ['fast', 'action', 'energy', 'movement', 'speed'],
            'calm': ['slow', 'peaceful', 'quiet', 'serene', 'relaxing'],
            'tension': ['dramatic', 'intense', 'suspenseful', 'nervous', 'stressful'],
            'joy': ['happy', 'cheerful', 'bright', 'colorful', 'smiling'],
            'sadness': ['dark', 'melancholic', 'slow', 'quiet', 'lonely']
        }
    
    def analyze_emotions(self, scenes: List[SceneAnalysis]) -> EmotionalAnalysis:
        """分析视频的情感内容"""
        try:
            if not scenes:
                return EmotionalAnalysis(
                    dominant_emotions=[],
                    emotional_arcs=[],
                    tension_peaks=[],
                    calm_periods=[],
                    emotional_complexity=0.0
                )
            
            # 基于场景特征推断情感
            emotion_timeline = []
            for scene in scenes:
                emotions = self._infer_emotions_from_scene(scene)
                emotion_timeline.append({
                    'time': (scene.start_time + scene.end_time) / 2,
                    'emotions': emotions,
                    'scene_features': {
                        'motion': scene.motion_intensity,
                        'faces': scene.face_count,
                        'brightness': scene.brightness,
                        'audio': scene.audio_energy
                    }
                })
            
            # 计算主导情感
            emotion_totals = defaultdict(float)
            for item in emotion_timeline:
                for emotion, intensity in item['emotions']:
                    emotion_totals[emotion] += intensity
            
            dominant_emotions = sorted(
                emotion_totals.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]  # 前5种主导情感
            
            # 识别情感弧线
            emotional_arcs = self._identify_emotional_arcs(emotion_timeline)
            
            # 识别紧张高峰和平静时期
            tension_peaks = self._identify_tension_peaks(emotion_timeline)
            calm_periods = self._identify_calm_periods(emotion_timeline)
            
            # 计算情感复杂度
            emotional_complexity = self._calculate_emotional_complexity(emotion_timeline)
            
            return EmotionalAnalysis(
                dominant_emotions=dominant_emotions,
                emotional_arcs=emotional_arcs,
                tension_peaks=tension_peaks,
                calm_periods=calm_periods,
                emotional_complexity=emotional_complexity
            )
            
        except Exception as e:
            self.logger.error(f"Error analyzing emotions: {str(e)}")
            return EmotionalAnalysis(
                dominant_emotions=[('neutral', 1.0)],
                emotional_arcs=[],
                tension_peaks=[],
                calm_periods=[],
                emotional_complexity=0.3
            )
    
    def _infer_emotions_from_scene(self, scene: SceneAnalysis) -> List[Tuple[str, float]]:
        """从场景特征推断情感"""
        emotions = []
        
        # 基于运动强度推断兴奋度
        if scene.motion_intensity > 0.6:
            emotions.append(('excitement', min(scene.motion_intensity, 1.0)))
        
        # 基于人脸数量推断社交情感
        if scene.face_count > 1:
            emotions.append(('joy', min(scene.face_count * 0.2, 1.0)))
        elif scene.face_count == 1:
            emotions.append(('focus', 0.5))
        
        # 基于亮度推断情绪
        if scene.brightness < 0.3:
            emotions.append(('serious', 1.0 - scene.brightness))
        elif scene.brightness > 0.8:
            emotions.append(('cheerful', scene.brightness))
        
        # 基于音频能量推断氛围
        if scene.audio_energy > 0.7:
            if scene.speech_detected:
                emotions.append(('tension', scene.audio_energy))
            elif scene.music_detected:
                emotions.append(('energy', scene.audio_energy))
        
        # 如果没有明显情感，添加中性情感
        if not emotions:
            emotions.append(('calm', 0.5))
        
        return emotions
    
    def _identify_emotional_arcs(self, timeline: List[Dict]) -> List[Dict[str, Any]]:
        """识别情感弧线"""
        if not timeline:
            return []
        
        arcs = []
        current_arc = {
            'start_time': timeline[0]['time'],
            'emotions': timeline[0]['emotions'],
            'peak_emotion': max(timeline[0]['emotions'], key=lambda x: x[1]) if timeline[0]['emotions'] else ('neutral', 0.0)
        }
        
        for i in range(1, len(timeline)):
            # 简单判断情感是否发生显著变化
            prev_peak = current_arc['peak_emotion']
            curr_item = timeline[i]
            if curr_item['emotions']:
                curr_peak = max(curr_item['emotions'], key=lambda x: x[1])
                # 如果主导情感发生变化，开始新弧线
                if prev_peak[0] != curr_peak[0]:
                    current_arc['end_time'] = (timeline[i]['time'] + timeline[i-1]['time']) / 2
                    arcs.append(current_arc)
                    
                    current_arc = {
                        'start_time': (timeline[i]['time'] + timeline[i-1]['time']) / 2,
                        'emotions': curr_item['emotions'],
                        'peak_emotion': curr_peak
                    }
        
        # 添加最后一个弧线
        current_arc['end_time'] = timeline[-1]['time']
        arcs.append(current_arc)
        
        return arcs
    
    def _identify_tension_peaks(self, timeline: List[Dict]) -> List[float]:
        """识别紧张高峰"""
        peaks = []
        for item in timeline:
            for emotion, intensity in item['emotions']:
                if emotion in ['tension', 'excitement', 'stress'] and intensity > 0.7:
                    peaks.append(item['time'])
                    break
        return peaks
    
    def _identify_calm_periods(self, timeline: List[Dict]) -> List[Tuple[float, float]]:
        """识别平静时期"""
        calm_periods = []
        in_calm = False
        calm_start = 0
        
        for item in timeline:
            is_calm = any(emotion in ['calm', 'peaceful', 'relaxing'] and intensity > 0.5 
                         for emotion, intensity in item['emotions'])
            
            if is_calm and not in_calm:
                # 进入平静期
                calm_start = item['time']
                in_calm = True
            elif not is_calm and in_calm:
                # 离开平静期
                calm_periods.append((calm_start, item['time']))
                in_calm = False
        
        # 如果最后仍在平静期，添加该段
        if in_calm:
            calm_periods.append((calm_start, timeline[-1]['time']))
        
        return calm_periods
    
    def _calculate_emotional_complexity(self, timeline: List[Dict]) -> float:
        """计算情感复杂度"""
        if not timeline:
            return 0.0
        
        # 计算情感种类的数量和变化频率
        unique_emotions = set()
        total_changes = 0
        
        for item in timeline:
            for emotion, _ in item['emotions']:
                unique_emotions.add(emotion)
        
        # 计算情感变化频率
        for i in range(1, len(timeline)):
            prev_emotions = {e for e, _ in timeline[i-1]['emotions']}
            curr_emotions = {e for e, _ in timeline[i]['emotions']}
            if prev_emotions != curr_emotions:
                total_changes += 1
        
        # 复杂度是情感种类数和变化频率的组合
        complexity = (len(unique_emotions) / 10.0 + total_changes / len(timeline)) / 2.0
        return min(complexity, 1.0)  # 限制在[0,1]范围内


class AudioAnalyzer:
    """音频分析器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def analyze_audio(self, video_path: str) -> Dict[str, Any]:
        """分析视频的音频内容"""
        try:
            # 使用moviepy提取音频
            clip = VideoFileClip(video_path)
            if not clip.audio:
                return {
                    'has_audio': False,
                    'duration': clip.duration,
                    'silence_ratio': 1.0,
                    'avg_volume': 0.0,
                    'peak_volume': 0.0,
                    'speech_ratio': 0.0,
                    'music_ratio': 0.0
                }
            
            if librosa is not None:
                # 使用librosa进行完整分析
                # 临时提取音频到文件进行分析
                temp_audio_path = video_path.replace('.mp4', '_temp.wav').replace('.mov', '_temp.wav')
                clip.audio.write_audiofile(temp_audio_path, verbose=False, logger=None)
                
                # 使用librosa分析音频
                y, sr = librosa.load(temp_audio_path)
                
                # 基本音频特征
                duration = librosa.get_duration(y=y, sr=sr)
                rms_energy = librosa.feature.rms(y=y)[0]
                avg_volume = float(np.mean(rms_energy))
                peak_volume = float(np.max(rms_energy))
                
                # 检测静音段落
                silence_threshold = np.mean(rms_energy) * 0.1  # 10%的平均能量作为阈值
                silent_frames = rms_energy < silence_threshold
                silence_ratio = float(np.sum(silent_frames)) / len(rms_energy)
                
                # 音调分析
                try:
                    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
                    chroma = librosa.feature.chroma_stft(y=y, sr=sr)
                    tonality = float(np.mean(chroma))
                except:
                    tempo = 0
                    tonality = 0.0
                
                # 音频频谱质心（用于区分语音和音乐）
                spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
                avg_spectral_centroid = float(np.mean(spectral_centroids))
                
                # 移除临时文件
                if os.path.exists(temp_audio_path):
                    os.remove(temp_audio_path)
                
                # 基于音频特征推断语音和音乐比例
                # 简化的推断逻辑
                speech_indicators = avg_spectral_centroid < 2000  # 语音通常频率较低
                music_indicators = avg_spectral_centroid > 3000 and tempo > 60  # 音乐通常频率较高且有节奏
                
                speech_ratio = 0.8 if speech_indicators and avg_volume > 0.01 else 0.2
                music_ratio = 0.8 if music_indicators and avg_volume > 0.01 else 0.2
                
                # 确保比例总和不超过1
                total_ratio = speech_ratio + music_ratio
                if total_ratio > 1.0:
                    speech_ratio *= 1.0 / total_ratio
                    music_ratio *= 1.0 / total_ratio
                
                clip.close()
                
                return {
                    'has_audio': True,
                    'duration': float(duration),
                    'silence_ratio': silence_ratio,
                    'avg_volume': avg_volume,
                    'peak_volume': peak_volume,
                    'tempo': float(tempo) if tempo else 0.0,
                    'tonality': tonality,
                    'spectral_centroid': avg_spectral_centroid,
                    'speech_ratio': speech_ratio,
                    'music_ratio': music_ratio,
                    'audio_analysis_timestamp': datetime.now().isoformat()
                }
            else:
                # 使用stub进行简化分析
                # 直接从moviepy获取音频数据
                audio_samples = clip.audio.to_soundarray()
                
                # 如果是立体声，转换为单声道
                if len(audio_samples.shape) > 1:
                    audio_samples = np.mean(audio_samples, axis=1)
                
                # 简化的音频分析
                duration = clip.duration
                rms_energy = self._compute_simple_rms(audio_samples)
                avg_volume = float(np.mean(rms_energy)) if len(rms_energy) > 0 else 0.0
                peak_volume = float(np.max(rms_energy)) if len(rms_energy) > 0 else 0.0
                
                # 检测静音段落
                silence_threshold = np.mean(rms_energy) * 0.1 if len(rms_energy) > 0 else 0.0
                silent_frames = rms_energy < silence_threshold if len(rms_energy) > 0 else np.array([])
                silence_ratio = float(np.sum(silent_frames)) / len(rms_energy) if len(rms_energy) > 0 else 1.0
                
                # 简化的节拍和音调分析
                tempo = 120.0  # 默认BPM
                tonality = 0.5  # 默认值
                avg_spectral_centroid = 1500.0  # 默认值
                
                # 简化的语音和音乐比例推断
                speech_indicators = avg_spectral_centroid < 2000
                music_indicators = avg_spectral_centroid > 3000 and tempo > 60
                
                speech_ratio = 0.8 if speech_indicators and avg_volume > 0.01 else 0.2
                music_ratio = 0.8 if music_indicators and avg_volume > 0.01 else 0.2
                
                # 确保比例总和不超过1
                total_ratio = speech_ratio + music_ratio
                if total_ratio > 1.0:
                    speech_ratio *= 1.0 / total_ratio
                    music_ratio *= 1.0 / total_ratio
                
                clip.close()
                
                return {
                    'has_audio': True,
                    'duration': float(duration),
                    'silence_ratio': silence_ratio,
                    'avg_volume': avg_volume,
                    'peak_volume': peak_volume,
                    'tempo': tempo,
                    'tonality': tonality,
                    'spectral_centroid': avg_spectral_centroid,
                    'speech_ratio': speech_ratio,
                    'music_ratio': music_ratio,
                    'audio_analysis_timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Error analyzing audio: {str(e)}")
            # 返回默认音频分析结果
            return {
                'has_audio': False,
                'duration': 0.0,
                'silence_ratio': 1.0,
                'avg_volume': 0.0,
                'peak_volume': 0.0,
                'tempo': 0.0,
                'tonality': 0.0,
                'spectral_centroid': 0.0,
                'speech_ratio': 0.0,
                'music_ratio': 0.0
            }
    
    def _compute_simple_rms(self, audio_samples: np.ndarray) -> np.ndarray:
        """计算简化的RMS值"""
        window_size = 2048
        hop_length = 512
        
        if len(audio_samples) < window_size:
            # 如果音频太短，直接返回整体RMS
            return np.array([np.sqrt(np.mean(audio_samples ** 2))])
        
        rms_values = []
        for i in range(0, len(audio_samples) - window_size, hop_length):
            frame = audio_samples[i:i + window_size]
            rms_val = np.sqrt(np.mean(frame ** 2))
            rms_values.append(rms_val)
        
        return np.array(rms_values)


# 全局高级分析实例
advanced_analytics = AdvancedAnalytics()