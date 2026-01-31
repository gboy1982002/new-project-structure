"""
增强版视频处理器 - 提供更丰富的视频处理功能
"""
import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional, Any

# 正确导入moviepy组件
try:
    import moviepy
    # 从moviepy模块直接获取类
    VideoFileClip = moviepy.VideoFileClip
    concatenate_videoclips = moviepy.concatenate_videoclips
    CompositeVideoClip = moviepy.CompositeVideoClip
    TextClip = moviepy.TextClip
    ColorClip = moviepy.ColorClip
    AudioFileClip = moviepy.AudioFileClip
    CompositeAudioClip = moviepy.CompositeAudioClip
except ImportError:
    # 如果还是失败，使用占位符，但会限制功能
    VideoFileClip = None
    concatenate_videoclips = None
    CompositeVideoClip = None
    TextClip = None
    ColorClip = None
    AudioFileClip = None
    CompositeAudioClip = None
    print("Warning: moviepy modules not available. Some video processing features will be disabled.")
from scenedetect import detect, ContentDetector
import os
import logging
from typing import List, Dict, Tuple, Optional
import tempfile
from collections import defaultdict


class EnhancedVideoProcessor:
    """
    增强版视频处理器，提供更丰富的视频分析和编辑功能
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def analyze_video_composition(self, video_path: str) -> Dict[str, Any]:
        """
        分析视频构图和视觉元素
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频构图分析结果
        """
        try:
            cap = cv2.VideoCapture(video_path)
            
            # 提取关键帧进行分析
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            duration = total_frames / fps
            
            frames_to_analyze = min(10, total_frames)  # 最多分析10帧
            frame_indices = np.linspace(0, total_frames - 1, frames_to_analyze, dtype=int)
            
            composition_analysis = {
                'avg_brightness': 0,
                'avg_contrast': 0,
                'motion_intensity': 0,
                'color_diversity': 0,
                'detected_objects': [],
                'scene_types': [],
                'aspect_ratios': [],
                'key_frames': []
            }
            
            brightness_values = []
            contrast_values = []
            motion_values = []
            
            prev_frame = None
            for i, frame_idx in enumerate(frame_indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if not ret:
                    continue
                
                # 存储关键帧
                composition_analysis['key_frames'].append({
                    'frame_number': frame_idx,
                    'timestamp': frame_idx / fps,
                    'frame_data': frame.copy()
                })
                
                # 计算亮度
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                brightness = np.mean(gray)
                brightness_values.append(brightness)
                
                # 计算对比度
                contrast = np.std(gray)
                contrast_values.append(contrast)
                
                # 计算运动强度
                if prev_frame is not None:
                    motion = cv2.norm(gray, prev_frame, cv2.NORM_L2)
                    motion_values.append(motion)
                
                prev_frame = gray.copy()
            
            cap.release()
            
            # 计算平均值
            if brightness_values:
                composition_analysis['avg_brightness'] = np.mean(brightness_values)
            if contrast_values:
                composition_analysis['avg_contrast'] = np.mean(contrast_values)
            if motion_values:
                composition_analysis['motion_intensity'] = np.mean(motion_values)
            
            # 根据亮度和对比度判断场景类型
            if composition_analysis['avg_brightness'] > 150:
                composition_analysis['scene_types'].append('bright_scene')
            elif composition_analysis['avg_brightness'] < 100:
                composition_analysis['scene_types'].append('dark_scene')
            
            if composition_analysis['motion_intensity'] > 50:
                composition_analysis['scene_types'].append('action_scene')
            else:
                composition_analysis['scene_types'].append('static_scene')
            
            return composition_analysis
            
        except Exception as e:
            self.logger.error(f"Video composition analysis failed: {str(e)}")
            return {
                'avg_brightness': 128,
                'avg_contrast': 50,
                'motion_intensity': 0,
                'detected_objects': [],
                'scene_types': ['unknown'],
                'aspect_ratios': [],
                'key_frames': []
            }
    
    def detect_advanced_scenes(self, video_path: str, method: str = 'content') -> List[Dict]:
        """
        使用高级算法检测视频中的场景变化
        
        Args:
            video_path: 视频文件路径
            method: 检测方法 ('content', 'threshold', 'histogram')
            
        Returns:
            场景列表，每个场景包含时间戳和特征
        """
        try:
            scenes = []
            
            if method == 'content':
                # 使用内容感知的场景检测
                cap = cv2.VideoCapture(video_path)
                fps = cap.get(cv2.CAP_PROP_FPS)
                
                prev_frame = None
                frame_count = 0
                scene_start = 0
                frame_diff_threshold = 0.3  # 调整阈值以适应不同场景
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    if prev_frame is not None:
                        # 计算帧间差异
                        diff = cv2.absdiff(prev_frame, frame)
                        diff_ratio = np.sum(diff) / (diff.shape[0] * diff.shape[1] * 255)
                        
                        if diff_ratio > frame_diff_threshold:
                            # 检测到场景变化
                            scenes.append({
                                'start_time': scene_start / fps,
                                'end_time': frame_count / fps,
                                'duration': (frame_count - scene_start) / fps,
                                'start_frame': scene_start,
                                'end_frame': frame_count,
                                'change_intensity': diff_ratio
                            })
                            scene_start = frame_count
                    
                    prev_frame = frame.copy()
                    frame_count += 1
                
                # 添加最后一个场景
                scenes.append({
                    'start_time': scene_start / fps,
                    'end_time': frame_count / fps,
                    'duration': (frame_count - scene_start) / fps,
                    'start_frame': scene_start,
                    'end_frame': frame_count,
                    'change_intensity': 0
                })
                
                cap.release()
            
            elif method == 'histogram':
                # 使用直方图比较检测场景变化
                cap = cv2.VideoCapture(video_path)
                fps = cap.get(cv2.CAP_PROP_FPS)
                
                prev_hist = None
                frame_count = 0
                scene_start = 0
                hist_diff_threshold = 0.3
                
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    
                    # 计算当前帧的直方图
                    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                    hist = cv2.calcHist([hsv], [0, 1], None, [50, 60], [0, 180, 0, 256])
                    hist = cv2.normalize(hist, hist).flatten()
                    
                    if prev_hist is not None:
                        # 计算直方图差异
                        diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
                        diff_score = 1 - diff  # 转换为差异分数
                        
                        if diff_score > hist_diff_threshold:
                            scenes.append({
                                'start_time': scene_start / fps,
                                'end_time': frame_count / fps,
                                'duration': (frame_count - scene_start) / fps,
                                'start_frame': scene_start,
                                'end_frame': frame_count,
                                'change_intensity': diff_score
                            })
                            scene_start = frame_count
                    
                    prev_hist = hist
                    frame_count += 1
                
                # 添加最后一个场景
                scenes.append({
                    'start_time': scene_start / fps,
                    'end_time': frame_count / fps,
                    'duration': (frame_count - scene_start) / fps,
                    'start_frame': scene_start,
                    'end_frame': frame_count,
                    'change_intensity': 0
                })
                
                cap.release()
            
            return scenes
            
        except Exception as e:
            self.logger.error(f"Advanced scene detection failed: {str(e)}")
            return []
    
    def extract_highlights_advanced(self, video_path: str, duration: int = 60, 
                                  criteria: Dict = None) -> List[Dict]:
        """
        使用高级算法提取视频亮点片段
        
        Args:
            video_path: 视频文件路径
            duration: 期望的亮点总时长（秒）
            criteria: 提取标准 {'motion': True, 'brightness': True, 'color_changes': True}
            
        Returns:
            亮点片段列表
        """
        if criteria is None:
            criteria = {
                'motion': True,
                'brightness_changes': True,
                'color_changes': True,
                'faces': True
            }
        
        try:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_duration = total_frames / fps
            
            # 分析视频内容
            frame_scores = []
            prev_frame = None
            
            for frame_num in range(total_frames):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                ret, frame = cap.read()
                if not ret:
                    break
                
                score = 0.0
                timestamp = frame_num / fps
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # 运动评分
                if criteria['motion'] and prev_frame is not None:
                    motion = cv2.norm(gray, prev_frame, cv2.NORM_L2)
                    score += motion * 0.3
                
                # 亮度变化评分
                if criteria['brightness_changes']:
                    brightness = np.mean(gray)
                    score += abs(brightness - 128) * 0.1  # 偏离中性亮度
                
                # 颜色多样性评分
                if criteria['color_changes']:
                    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                    saturation = np.mean(hsv[:, :, 1])
                    score += saturation * 0.1
                
                # 人脸检测评分
                if criteria['faces']:
                    face_score = self._detect_faces_in_frame(frame)
                    score += face_score * 0.5
                
                frame_scores.append({
                    'frame_num': frame_num,
                    'timestamp': timestamp,
                    'score': score
                })
                
                prev_frame = gray
            
            cap.release()
            
            # 根据得分选择亮点片段
            frame_scores.sort(key=lambda x: x['score'], reverse=True)
            
            # 选择得分最高的片段，确保它们在时间上分布均匀
            selected_frames = []
            min_time_gap = max(5, total_duration / 20)  # 至少间隔5秒或总时长的1/20
            
            for frame_info in frame_scores:
                if not selected_frames:
                    selected_frames.append(frame_info)
                else:
                    # 检查与已选帧的时间距离
                    too_close = False
                    for selected in selected_frames:
                        if abs(frame_info['timestamp'] - selected['timestamp']) < min_time_gap:
                            too_close = True
                            break
                    
                    if not too_close:
                        selected_frames.append(frame_info)
                    
                    # 如果已选帧足够，停止选择
                    if len(selected_frames) >= max(1, int(duration / 5)):
                        break
            
            # 将选中的帧组织成片段
            highlights = []
            for i, frame_info in enumerate(sorted(selected_frames, key=lambda x: x['timestamp'])):
                start_time = max(0, frame_info['timestamp'] - 2.5)  # 前后扩展2.5秒
                end_time = min(total_duration, frame_info['timestamp'] + 2.5)
                
                highlights.append({
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': end_time - start_time,
                    'importance_score': frame_info['score'],
                    'center_timestamp': frame_info['timestamp']
                })
            
            return highlights
            
        except Exception as e:
            self.logger.error(f"Advanced highlight extraction failed: {str(e)}")
            return []
    
    def _detect_faces_in_frame(self, frame) -> float:
        """
        检测帧中的人脸
        
        Args:
            frame: 图像帧
            
        Returns:
            人脸检测得分
        """
        try:
            # 简单的边缘检测来模拟人脸检测（实际应用中应使用专门的人脸检测库）
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = faces_cascade.detectMultiScale(gray, 1.1, 4)
            return len(faces) * 10  # 每个人脸贡献10分
        except:
            return 0
    
    def apply_advanced_edits(self, video_path: str, edits: Dict) -> str:
        """
        应用高级编辑操作
        
        Args:
            video_path: 输入视频路径
            edits: 编辑指令字典
            
        Returns:
            输出视频路径
        """
        try:
            clip = VideoFileClip(video_path)
            output_path = f"temp/advanced_output_{os.getpid()}_{hash(video_path)}.mp4"
            
            # 应用高级滤镜效果
            if 'filters' in edits:
                for filter_name, filter_params in edits['filters'].items():
                    if filter_name == 'vintage':
                        clip = self._apply_vintage_filter(clip)
                    elif filter_name == 'cinematic':
                        clip = self._apply_cinematic_filter(clip)
                    elif filter_name == 'bw':
                        clip = self._apply_bw_filter(clip)
            
            # 应用高级色彩校正
            if 'color_correction' in edits:
                cc_params = edits['color_correction']
                clip = self._apply_color_correction(clip, cc_params)
            
            # 应用高级音频处理
            if 'audio_enhancement' in edits:
                ae_params = edits['audio_enhancement']
                if clip.audio:
                    clip = clip.set_audio(self._enhance_audio(clip.audio, ae_params))
            
            # 应用转场效果
            if 'transitions' in edits:
                # 这里需要特殊处理，因为转场通常在剪辑片段之间应用
                pass
            
            # 保存视频
            clip.write_videofile(output_path, codec='libx264', audio_codec='aac', temp_audiofile='temp-audio.m4a', remove_temp=True)
            clip.close()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Advanced editing failed: {str(e)}")
            raise e
    
    def _apply_vintage_filter(self, clip):
        """应用复古滤镜"""
        def filter_func(get_frame, t):
            frame = get_frame(t)
            # 简化的复古效果：降低饱和度，增加暖色调
            frame = frame.astype(np.float32)
            # 降低蓝色通道
            frame[:, :, 0] *= 0.8
            # 增加红色和绿色通道
            frame[:, :, 1] *= 1.1
            frame[:, :, 2] *= 1.1
            return np.clip(frame, 0, 255).astype(np.uint8)
        
        return clip.fl(filter_func)
    
    def _apply_cinematic_filter(self, clip):
        """应用电影感滤镜"""
        def filter_func(get_frame, t):
            frame = get_frame(t)
            # 增加对比度，降低饱和度
            frame = frame.astype(np.float32)
            # 提高对比度
            frame = np.power(frame / 255.0, 0.8) * 255
            # 稍微降低饱和度
            frame_hsv = cv2.cvtColor(frame.astype(np.uint8), cv2.COLOR_RGB2HSV)
            frame_hsv[:, :, 1] *= 0.9  # 降低饱和度
            frame = cv2.cvtColor(frame_hsv, cv2.COLOR_HSV2RGB)
            return np.clip(frame, 0, 255).astype(np.uint8)
        
        return clip.fl(filter_func)
    
    def _apply_bw_filter(self, clip):
        """应用黑白滤镜"""
        def filter_func(get_frame, t):
            frame = get_frame(t)
            # 转换为灰度
            gray = np.dot(frame[...,:3], [0.2989, 0.5870, 0.1140])
            frame_bw = np.stack([gray, gray, gray], axis=-1)
            return frame_bw.astype(np.uint8)
        
        return clip.fl(filter_func)
    
    def _apply_color_correction(self, clip, params):
        """应用色彩校正"""
        def filter_func(get_frame, t):
            frame = get_frame(t)
            frame = frame.astype(np.float32)
            
            # 应用亮度调整
            brightness = params.get('brightness', 1.0)
            frame += (brightness - 1.0) * 50
            
            # 应用对比度调整
            contrast = params.get('contrast', 1.0)
            frame = (frame - 128) * contrast + 128
            
            # 应用饱和度调整
            saturation = params.get('saturation', 1.0)
            if saturation != 1.0:
                # 转换到HSV空间调整饱和度
                frame_rgb = np.clip(frame, 0, 255).astype(np.uint8)
                frame_hsv = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2HSV)
                frame_hsv[:, :, 1] = np.clip(frame_hsv[:, :, 1] * saturation, 0, 255)
                frame = cv2.cvtColor(frame_hsv, cv2.COLOR_HSV2RGB).astype(np.float32)
            
            return np.clip(frame, 0, 255).astype(np.uint8)
        
        return clip.fl(filter_func)
    
    def _enhance_audio(self, audio, params):
        """增强音频"""
        # 应用音量标准化
        if params.get('normalize', False):
            audio = audio.normalize()
        
        # 应用降噪（简化版）
        if params.get('noise_reduction', False):
            # 实际降噪需要更复杂的算法
            pass
        
        # 应用均衡器
        eq_params = params.get('equalizer', {})
        if eq_params:
            # 应用简单的音调调整
            if 'bass' in eq_params:
                audio = audio.audio_fadein(1).audio_fadeout(1)  # 简化处理
        
        return audio
    
    def add_advanced_subtitles(self, video_path: str, subtitles: List[Dict]) -> str:
        """
        为视频添加高级字幕效果
        
        Args:
            video_path: 输入视频路径
            subtitles: 字幕列表，每个字幕包含样式信息
            
        Returns:
            添加字幕后的新视频路径
        """
        try:
            # 创建输出目录
            os.makedirs("outputs", exist_ok=True)
            
            # 加载原始视频
            video = VideoFileClip(video_path)
            
            # 创建字幕剪辑列表
            subtitle_clips = []
            
            for subtitle in subtitles:
                text = subtitle.get('text', '')
                start_time = subtitle.get('start_time', 0)
                end_time = subtitle.get('end_time', start_time + 3)  # 默认3秒
                style = subtitle.get('style', {})
                
                if text:
                    # 获取样式参数
                    fontsize = style.get('font_size', 'medium')
                    fontsize_map = {'small': 16, 'medium': 24, 'large': 32, 'xlarge': 48}
                    fontsize_val = fontsize_map.get(fontsize, 24)
                    
                    color = style.get('color', 'white')
                    bg_color = style.get('bg_color', 'black')
                    font = style.get('font', 'Arial')
                    position = style.get('position', 'center')
                    
                    # 创建文本剪辑
                    txt_clip = TextClip(
                        text, 
                        fontsize=fontsize_val, 
                        color=color,
                        bg_color=bg_color,
                        font=font,
                        method='caption',  # 支持换行
                        size=(video.size[0]*0.8, None)  # 限制宽度
                    )
                    
                    # 设置位置和持续时间
                    pos_map = {
                        'top_left': ('left', 'top'),
                        'top_center': ('center', 'top'),
                        'top_right': ('right', 'top'),
                        'center_left': ('left', 'center'),
                        'center': ('center', 'center'),
                        'center_right': ('right', 'center'),
                        'bottom_left': ('left', 'bottom'),
                        'bottom_center': ('center', 'bottom'),
                        'bottom_right': ('right', 'bottom')
                    }
                    txt_pos = pos_map.get(position, ('center', 0.8))  # 默认底部居中
                    
                    txt_clip = txt_clip.set_position(txt_pos).set_start(start_time).set_duration(end_time - start_time)
                    
                    # 添加淡入淡出效果
                    fade_duration = 0.3
                    txt_clip = txt_clip.crossfadein(fade_duration).crossfadeout(fade_duration)
                    
                    subtitle_clips.append(txt_clip)
            
            # 合成视频和字幕
            if subtitle_clips:
                final_video = CompositeVideoClip([video] + subtitle_clips)
            else:
                final_video = video
            
            # 生成输出文件名
            base_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"outputs/advanced_subtitled_{base_name}.mp4"
            
            # 写入文件
            final_video.write_videofile(
                output_path, 
                codec='libx264', 
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a', 
                remove_temp=True
            )
            
            # 关闭剪辑释放内存
            video.close()
            final_video.close()
            
            # 关闭所有字幕剪辑
            for clip in subtitle_clips:
                if hasattr(clip, 'close'):
                    clip.close()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Advanced subtitle addition failed: {str(e)}")
            raise e
    
    def create_highlight_reel(self, video_path: str, highlights: List[Dict], 
                            output_duration: int = 60) -> str:
        """
        创建亮点集锦
        
        Args:
            video_path: 原始视频路径
            highlights: 亮点片段列表
            output_duration: 输出视频目标时长
            
        Returns:
            亮点集锦视频路径
        """
        try:
            # 创建输出目录
            os.makedirs("outputs", exist_ok=True)
            
            # 加载原始视频
            original_clip = VideoFileClip(video_path)
            
            # 创建片段列表
            clips = []
            total_importance = sum(h['importance_score'] for h in highlights)
            
            for highlight in highlights:
                start_time = highlight['start_time']
                end_time = highlight['end_time']
                
                # 根据重要性调整片段速度
                importance_ratio = highlight['importance_score'] / total_importance if total_importance > 0 else 1
                speed_factor = max(0.5, min(2.0, 1.5 - importance_ratio))  # 重要性高的放慢，不重要的加快
                
                # 提取片段
                clip_segment = original_clip.subclip(start_time, end_time)
                
                # 调整速度
                if speed_factor != 1.0:
                    clip_segment = clip_segment.speedx(speed_factor)
                
                clips.append(clip_segment)
            
            # 连接所有片段
            if clips:
                final_clip = concatenate_videoclips(clips, method="compose")
                
                # 调整总体时长到目标时长
                if final_clip.duration > output_duration:
                    speed_adjustment = final_clip.duration / output_duration
                    final_clip = final_clip.speedx(speed_adjustment)
                
                # 生成输出文件名
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = f"outputs/highlight_reel_{base_name}.mp4"
                
                # 写入文件
                final_clip.write_videofile(
                    output_path, 
                    codec='libx264', 
                    audio_codec='aac',
                    temp_audiofile='temp-audio.m4a', 
                    remove_temp=True
                )
                
                # 关闭剪辑释放内存
                original_clip.close()
                final_clip.close()
                
                return output_path
            else:
                # 如果没有亮点，返回原始视频的一个短片段
                short_clip = original_clip.subclip(0, min(10, original_clip.duration))
                
                base_name = os.path.splitext(os.path.basename(video_path))[0]
                output_path = f"outputs/highlight_reel_{base_name}.mp4"
                
                short_clip.write_videofile(
                    output_path, 
                    codec='libx264', 
                    audio_codec='aac',
                    temp_audiofile='temp-audio.m4a', 
                    remove_temp=True
                )
                
                original_clip.close()
                short_clip.close()
                
                return output_path
            
        except Exception as e:
            self.logger.error(f"Highlight reel creation failed: {str(e)}")
            raise e
    
    def stabilize_video(self, video_path: str) -> str:
        """
        稳定视频（减少抖动）
        
        Args:
            video_path: 输入视频路径
            
        Returns:
            稳定后的视频路径
        """
        try:
            # 创建输出目录
            os.makedirs("outputs", exist_ok=True)
            
            # 注意：完整的视频稳定需要复杂的算法，这里提供一个框架
            # 实际实现可能需要使用专门的库如OpenCV的光流算法
            cap = cv2.VideoCapture(video_path)
            
            # 获取视频属性
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # 创建输出视频
            base_name = os.path.splitext(os.path.basename(video_path))[0]
            output_path = f"outputs/stabilized_{base_name}.mp4"
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            # 读取所有帧
            frames = []
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                frames.append(frame)
            
            cap.release()
            
            # 简化的稳定算法：计算帧间变换并平滑
            # 这里仅作演示，实际稳定需要更复杂的算法
            for i, frame in enumerate(frames):
                # 在实际实现中，这里会应用计算出的稳定变换
                out.write(frame)
            
            out.release()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Video stabilization failed: {str(e)}")
            # 如果稳定失败，返回原视频
            return video_path