"""
智能视频处理器
基于分析结果执行智能视频编辑操作
"""
import os
import tempfile
import logging
from typing import Dict, Any, List, Tuple
from moviepy.editor import VideoFileClip, concatenate_videoclips, CompositeVideoClip, ColorClip
from moviepy.video.fx.all import resize, crop
import numpy as np
from .advanced_analytics import SceneAnalysis
from .editing_advisor import EditSuggestion, EditType


class IntelligentVideoProcessor:
    """
    智能视频处理器
    根据分析结果和编辑建议执行智能视频编辑
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def apply_editing_suggestions(self, input_path: str, suggestions: List[Dict[str, Any]], 
                                 output_path: str) -> str:
        """
        应用编辑建议到视频
        
        Args:
            input_path: 输入视频路径
            suggestions: 编辑建议列表
            output_path: 输出视频路径
            
        Returns:
            处理后的视频路径
        """
        try:
            self.logger.info(f"Applying {len(suggestions)} editing suggestions to {input_path}")
            
            # 按优先级和影响分数排序建议
            sorted_suggestions = sorted(
                suggestions, 
                key=lambda x: (self._priority_to_int(x.get('priority', 'medium')), x.get('impact_score', 0.0)), 
                reverse=True
            )
            
            # 加载视频
            clip = VideoFileClip(input_path)
            
            # 按顺序应用建议
            processed_clip = clip
            for suggestion in sorted_suggestions:
                processed_clip = self._apply_single_suggestion(processed_clip, suggestion)
            
            # 写入输出文件
            processed_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            # 关闭clip释放资源
            clip.close()
            if processed_clip != clip:
                processed_clip.close()
            
            self.logger.info(f"Successfully applied editing suggestions to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error applying editing suggestions: {str(e)}")
            # 确保资源被释放
            try:
                if 'clip' in locals():
                    clip.close()
                if 'processed_clip' in locals() and processed_clip != clip:
                    processed_clip.close()
            except:
                pass
            raise
    
    def _priority_to_int(self, priority: str) -> int:
        """将优先级字符串转换为整数以便排序"""
        priority_map = {
            'critical': 4,
            'high': 3,
            'medium': 2,
            'low': 1
        }
        return priority_map.get(priority, 2)
    
    def _apply_single_suggestion(self, clip: VideoFileClip, suggestion: Dict[str, Any]) -> VideoFileClip:
        """应用单个编辑建议"""
        try:
            edit_type = suggestion.get('type', '')
            start_time = suggestion.get('start_time')
            end_time = suggestion.get('end_time')
            parameters = suggestion.get('parameters', {})
            
            # 如果指定了时间范围，先裁剪片段
            if start_time is not None and end_time is not None:
                clip = clip.subclip(start_time, end_time)
            
            # 根据编辑类型应用相应效果
            if edit_type == 'trim':
                return self._apply_trim(clip, parameters)
            elif edit_type == 'speed':
                return self._apply_speed(clip, parameters)
            elif edit_type == 'transition':
                return self._apply_transition(clip, parameters)
            elif edit_type == 'color_correct':
                return self._apply_color_correction(clip, parameters)
            elif edit_type == 'audio_mix':
                return self._apply_audio_mix(clip, parameters)
            elif edit_type == 'filter':
                return self._apply_filter(clip, parameters)
            elif edit_type == 'cut':
                return self._apply_cut(clip, parameters)
            elif edit_type == 'enhance':
                return self._apply_enhancement(clip, parameters)
            elif edit_type == 'split':
                # 分割已经在时间裁剪步骤中处理
                return clip
            else:
                self.logger.warning(f"Unknown edit type: {edit_type}")
                return clip
                
        except Exception as e:
            self.logger.error(f"Error applying suggestion {suggestion.get('type', 'unknown')}: {str(e)}")
            return clip
    
    def _apply_trim(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用修剪建议"""
        try:
            target_ratio = parameters.get('target_duration_ratio', 1.0)
            if target_ratio < 1.0:
                # 计算新的持续时间
                new_duration = clip.duration * target_ratio
                # 简单地截取前面部分
                return clip.subclip(0, new_duration)
            return clip
        except Exception as e:
            self.logger.error(f"Error applying trim: {str(e)}")
            return clip
    
    def _apply_speed(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用速度调整"""
        try:
            speed_factor = parameters.get('speed_factor')
            if speed_factor:
                return clip.speedx(speed_factor)
            
            speed_up_ratio = parameters.get('speed_up_ratio')
            if speed_up_ratio:
                return clip.speedx(speed_up_ratio)
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying speed: {str(e)}")
            return clip
    
    def _apply_transition(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用转场效果"""
        try:
            transition_type = parameters.get('transition_type', 'fade')
            intensity = parameters.get('intensity', 0.5)
            
            # 这里只是简单实现，实际可能需要更复杂的转场逻辑
            if transition_type == 'fade':
                # 应用淡入淡出效果
                return clip.crossfadein(0.3 * intensity).crossfadeout(0.3 * intensity)
            elif transition_type == 'motion_blur':
                # 应用运动模糊效果
                return clip
            else:
                return clip
        except Exception as e:
            self.logger.error(f"Error applying transition: {str(e)}")
            return clip
    
    def _apply_color_correction(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用颜色校正"""
        try:
            brightness = parameters.get('brightness', 1.0)
            contrast = parameters.get('contrast', 1.0)
            saturation = parameters.get('saturation', 1.0)
            
            # 应用亮度调整
            if brightness != 1.0:
                clip = clip.fl_image(lambda img: np.clip(img * brightness, 0, 255).astype(np.uint8))
            
            # 对比度和饱和度调整更复杂，这里简化处理
            return clip
        except Exception as e:
            self.logger.error(f"Error applying color correction: {str(e)}")
            return clip
    
    def _apply_audio_mix(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用音频混合"""
        try:
            if not clip.audio:
                return clip
            
            volume_multiplier = parameters.get('volume_multiplier')
            if volume_multiplier:
                return clip.volumex(volume_multiplier)
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying audio mix: {str(e)}")
            return clip
    
    def _apply_filter(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用滤镜"""
        try:
            filter_type = parameters.get('filter_type', '')
            intensity = parameters.get('intensity', 0.5)
            
            if filter_type == 'vibrant':
                # 增加饱和度
                return clip.fl_image(lambda img: self._adjust_saturation(img, 1.0 + intensity))
            elif filter_type == 'soft':
                # 应用轻微模糊
                from moviepy.video.fx.blur import blur
                return clip.fx(blur, intensity)
            elif filter_type == 'black_white':
                # 黑白滤镜
                return clip.fl_image(lambda img: np.dot(img[...,:3], [0.2989, 0.5870, 0.1140])[..., np.newaxis].repeat(3, axis=2).astype(np.uint8))
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying filter: {str(e)}")
            return clip
    
    def _apply_cut(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用剪切"""
        try:
            # 根据参数决定如何剪切，比如移除静音部分等
            return clip
        except Exception as e:
            self.logger.error(f"Error applying cut: {str(e)}")
            return clip
    
    def _apply_enhancement(self, clip: VideoFileClip, parameters: Dict[str, Any]) -> VideoFileClip:
        """应用增强效果"""
        try:
            effect = parameters.get('effect', '')
            intensity = parameters.get('intensity', 0.5)
            
            if effect == 'face_smooth':
                # 人脸平滑处理（简化版）
                return clip
            elif effect == 'sharpen':
                # 锐化处理
                return clip
            elif effect == 'stabilize':
                # 稳定处理（简化版）
                return clip
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying enhancement: {str(e)}")
            return clip
    
    def _adjust_saturation(self, img, factor):
        """调整图像饱和度"""
        # 将RGB转换为HSV
        img_hsv = np.array(img).astype(np.float32) / 255.0
        # 这里简化处理，实际应该转换到HSV空间调整饱和度
        img_hsv = np.clip(img_hsv * factor, 0, 1)
        return (img_hsv * 255).astype(np.uint8)
    
    def create_highlight_reel(self, input_path: str, highlights: List[Dict[str, Any]], 
                             output_path: str, target_duration: float = 60.0) -> str:
        """
        创建亮点集锦
        
        Args:
            input_path: 输入视频路径
            highlights: 亮点列表
            output_path: 输出路径
            target_duration: 目标时长
            
        Returns:
            亮点集锦视频路径
        """
        try:
            self.logger.info(f"Creating highlight reel from {len(highlights)} highlights")
            
            clip = VideoFileClip(input_path)
            highlight_clips = []
            
            # 计算每个亮点的时长
            num_highlights = len(highlights)
            if num_highlights == 0:
                raise ValueError("No highlights provided")
            
            base_duration_per_highlight = target_duration / num_highlights
            
            for highlight in highlights:
                start_time = highlight.get('start_time', 0)
                end_time = highlight.get('end_time', start_time + 5)  # 默认5秒
                
                # 限制片段长度
                segment_duration = min(end_time - start_time, base_duration_per_highlight)
                end_time = start_time + segment_duration
                
                # 裁剪片段
                segment = clip.subclip(start_time, end_time)
                
                # 根据类型添加特殊效果
                highlight_type = highlight.get('type', '')
                if highlight_type == 'engagement_peak':
                    # 为参与度峰值添加强调效果
                    segment = segment.resize(1.1).fadein(0.2).fadeout(0.2)
                
                highlight_clips.append(segment)
            
            # 连接所有高亮片段
            if len(highlight_clips) == 1:
                final_clip = highlight_clips[0]
            else:
                final_clip = concatenate_videoclips(highlight_clips, method='compose')
            
            # 如果需要，调整总时长
            if final_clip.duration > target_duration:
                # 如果超时，加速播放
                speed_factor = final_clip.duration / target_duration
                final_clip = final_clip.speedx(speed_factor)
            
            # 写入输出文件
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            # 释放资源
            clip.close()
            final_clip.close()
            
            self.logger.info(f"Highlight reel created: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error creating highlight reel: {str(e)}")
            # 确保资源被释放
            try:
                if 'clip' in locals():
                    clip.close()
                if 'final_clip' in locals():
                    final_clip.close()
            except:
                pass
            raise
    
    def apply_editing_script(self, input_path: str, editing_script: Dict[str, Any], 
                           output_path: str) -> str:
        """
        应用编辑脚本
        
        Args:
            input_path: 输入视频路径
            editing_script: 编辑脚本
            output_path: 输出路径
            
        Returns:
            处理后的视频路径
        """
        try:
            self.logger.info("Applying editing script")
            
            clip = VideoFileClip(input_path)
            processed_clip = clip
            
            # 应用预处理
            preprocessing = editing_script.get('preprocessing', {})
            if preprocessing.get('highlight_extraction', {}).get('enabled'):
                # 提取亮点
                target_duration = preprocessing['highlight_extraction'].get('target_duration', 30)
                highlights = self._extract_highlights(clip, target_duration)
                if highlights:
                    # 创建亮点集锦
                    temp_output = output_path.replace('.mp4', '_temp_highlights.mp4')
                    self.create_highlight_reel(input_path, highlights, temp_output, target_duration)
                    # 重新加载处理过的视频
                    processed_clip.close()
                    processed_clip = VideoFileClip(temp_output)
            
            # 应用编辑管道
            editing_pipeline = editing_script.get('editing_pipeline', [])
            for stage in editing_pipeline:
                stage_name = stage.get('stage', '')
                operations = stage.get('operations', [])
                
                for operation in operations:
                    op_name = operation.get('operation', '')
                    params = operation.get('parameters', {})
                    
                    if op_name == 'stabilize_video':
                        processed_clip = self._apply_stabilization(processed_clip, params)
                    elif op_name == 'reduce_noise':
                        processed_clip = self._apply_noise_reduction(processed_clip, params)
                    elif op_name == 'color_correction':
                        processed_clip = self._apply_detailed_color_correction(processed_clip, params)
                    elif op_name == 'audio_mixing':
                        processed_clip = self._apply_detailed_audio_mixing(processed_clip, params)
            
            # 应用后期处理
            postprocessing = editing_script.get('postprocessing', {})
            format_conversion = postprocessing.get('format_conversion', {})
            
            # 写入输出文件
            processed_clip.write_videofile(
                output_path, 
                codec=format_conversion.get('target_format', 'libx264'),
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True
            )
            
            # 清理临时文件
            temp_files = [f for f in os.listdir('.') if f.startswith('temp-')]
            for temp_file in temp_files:
                try:
                    os.remove(temp_file)
                except:
                    pass
            
            # 释放资源
            clip.close()
            if processed_clip != clip:
                processed_clip.close()
            
            self.logger.info(f"Editing script applied: {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Error applying editing script: {str(e)}")
            # 确保资源被释放
            try:
                if 'clip' in locals():
                    clip.close()
                if 'processed_clip' in locals() and processed_clip != clip:
                    processed_clip.close()
            except:
                pass
            raise
    
    def _extract_highlights(self, clip: VideoFileClip, target_duration: float) -> List[Dict[str, Any]]:
        """提取视频亮点（简化版实现）"""
        try:
            # 简化的亮点提取：每隔一定时间取一个片段
            interval = clip.duration / min(10, int(clip.duration / 5))  # 最多10个片段
            highlights = []
            
            for i in range(min(10, int(clip.duration / 5))):
                start_time = i * interval
                end_time = min(start_time + 5, clip.duration)  # 每个片段5秒
                
                highlights.append({
                    'start_time': start_time,
                    'end_time': end_time,
                    'type': 'time_based_highlight',
                    'score': 1.0
                })
            
            return highlights
        except Exception as e:
            self.logger.error(f"Error extracting highlights: {str(e)}")
            return []
    
    def _apply_stabilization(self, clip: VideoFileClip, params: Dict[str, Any]) -> VideoFileClip:
        """应用视频稳定（简化版）"""
        try:
            # 简化实现：轻微放大以补偿可能的抖动
            smoothing_factor = params.get('smoothing_factor', 0.8)
            scale_factor = 1.0 + (1.0 - smoothing_factor) * 0.1  # 轻微放大
            
            return clip.resize(scale_factor)
        except Exception as e:
            self.logger.error(f"Error applying stabilization: {str(e)}")
            return clip
    
    def _apply_noise_reduction(self, clip: VideoFileClip, params: Dict[str, Any]) -> VideoFileClip:
        """应用降噪（简化版）"""
        try:
            method = params.get('method', 'gaussian_blur')
            intensity = params.get('intensity', 'light')
            
            # 简化实现：轻微模糊
            if method == 'gaussian_blur' and intensity != 'none':
                from moviepy.video.fx.blur import blur
                blur_amount = 0.5 if intensity == 'heavy' else 0.1
                return clip.fx(blur, blur_amount)
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying noise reduction: {str(e)}")
            return clip
    
    def _apply_detailed_color_correction(self, clip: VideoFileClip, params: Dict[str, Any]) -> VideoFileClip:
        """应用详细颜色校正"""
        try:
            temperature = params.get('temperature', 'neutral')
            saturation = params.get('saturation', 'moderate')
            contrast = params.get('contrast', 'balanced')
            
            # 根据温度调整
            if temperature == 'cool_tones_to_balance_brightness':
                clip = clip.fl_image(lambda img: self._adjust_temperature(img, 'cool'))
            elif temperature == 'warm_tones_to_add_depth':
                clip = clip.fl_image(lambda img: self._adjust_temperature(img, 'warm'))
            
            # 饱和度调整
            if saturation == 'moderate_enhancement':
                clip = clip.fl_image(lambda img: self._adjust_saturation(img, 1.2))
            
            return clip
        except Exception as e:
            self.logger.error(f"Error applying color correction: {str(e)}")
            return clip
    
    def _apply_detailed_audio_mixing(self, clip: VideoFileClip, params: Dict[str, Any]) -> VideoFileClip:
        """应用详细音频混合"""
        try:
            if not clip.audio:
                return clip
            
            dialogue_level = params.get('dialogue_level', -18)
            music_level = params.get('music_level', -20)
            apply_compression = params.get('apply_compression', False)
            
            # 简化的音量调整
            volume_factor = 10**(abs(dialogue_level)/20) if dialogue_level < 0 else 1.0
            return clip.volumex(min(volume_factor, 2.0))  # 限制最大放大倍数
            
        except Exception as e:
            self.logger.error(f"Error applying audio mixing: {str(e)}")
            return clip
    
    def _adjust_temperature(self, img, temp_type: str):
        """调整色温"""
        img_array = np.array(img).astype(np.float32)
        
        if temp_type == 'warm':
            # 增加红色和黄色
            img_array[:, :, 0] *= 1.1  # R
            img_array[:, :, 1] *= 1.05  # G
        elif temp_type == 'cool':
            # 增加蓝色
            img_array[:, :, 2] *= 1.1  # B
            img_array[:, :, 0] *= 0.95  # R
        
        return np.clip(img_array, 0, 255).astype(np.uint8)


# 全局智能视频处理器实例
intelligent_video_processor = IntelligentVideoProcessor()