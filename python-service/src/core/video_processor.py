import cv2
import numpy as np
import moviepy
from moviepy import VideoFileClip, concatenate_videoclips
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip
from moviepy.video.VideoClip import TextClip
from moviepy.audio.io.AudioFileClip import AudioFileClip
from moviepy.audio.AudioClip import CompositeAudioClip
from scenedetect import detect, ContentDetector
import os
import logging
from typing import List, Dict, Tuple, Optional


class VideoProcessor:
    """
    视频处理器类，负责视频的基本处理和分析
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def detect_scenes(self, video_path: str, threshold: float = 0.3) -> List[Tuple[int, int]]:
        """
        检测视频中的场景变化
        
        Args:
            video_path: 视频文件路径
            threshold: 检测阈值
            
        Returns:
            场景列表，每个场景包含起始帧和结束帧
        """
        try:
            # 使用scenedetect库检测场景变化
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            scenes = []
            prev_frame = None
            frame_count = 0
            scene_start = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                if prev_frame is not None:
                    # 计算帧间差异
                    diff = cv2.absdiff(prev_frame, frame)
                    diff_ratio = np.sum(diff) / (diff.shape[0] * diff.shape[1] * 255)
                    
                    if diff_ratio > threshold:
                        # 检测到场景变化
                        scenes.append((int(scene_start/fps), int(frame_count/fps)))
                        scene_start = frame_count
                
                prev_frame = frame.copy()
                frame_count += 1
            
            cap.release()
            
            # 添加最后一个场景
            scenes.append((int(scene_start/fps), int(frame_count/fps)))
            
            return scenes
            
        except Exception as e:
            self.logger.error(f"Scene detection failed: {str(e)}")
            return []
    
    def extract_highlights(self, video_path: str, duration: int = 60) -> List[Dict]:
        """
        提取视频亮点片段
        
        Args:
            video_path: 视频文件路径
            duration: 期望的亮点总时长（秒）
            
        Returns:
            亮点片段列表
        """
        try:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_duration = total_frames / fps
            
            # 计算每个亮点片段的目标时长
            target_duration = min(duration, total_duration)
            num_segments = max(1, int(total_duration / target_duration))
            
            segment_duration = target_duration / num_segments
            segments = []
            
            for i in range(num_segments):
                start_time = i * (total_duration / num_segments)
                end_time = min(start_time + segment_duration, total_duration)
                
                segments.append({
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': end_time - start_time
                })
            
            cap.release()
            return segments
            
        except Exception as e:
            self.logger.error(f"Highlight extraction failed: {str(e)}")
            return []
    
    def apply_basic_edits(self, video_path: str, edits: Dict) -> str:
        """
        应用基本编辑操作
        
        Args:
            video_path: 输入视频路径
            edits: 编辑指令字典
            
        Returns:
            输出视频路径
        """
        try:
            clip = VideoFileClip(video_path)
            output_path = f"temp/output_{os.getpid()}_{hash(video_path)}.mp4"
            
            # 应用裁剪
            if 'crop' in edits:
                crop_params = edits['crop']
                clip = clip.crop(
                    x1=crop_params.get('x1', 0),
                    y1=crop_params.get('y1', 0),
                    x2=crop_params.get('x2', clip.size[0]),
                    y2=crop_params.get('y2', clip.size[1])
                )
            
            # 应用速度调整
            if 'speed' in edits and edits['speed'] != 1.0:
                clip = clip.speedx(edits['speed'])
            
            # 应用亮度调整
            if 'brightness' in edits and edits['brightness'] != 1.0:
                clip = clip.fl_image(lambda img: np.clip(img * edits['brightness'], 0, 255).astype(np.uint8))
            
            # 应用对比度调整
            if 'contrast' in edits and edits['contrast'] != 1.0:
                clip = clip.fl_image(
                    lambda img: np.clip(
                        (img - 128) * edits['contrast'] + 128, 0, 255
                    ).astype(np.uint8)
                )
            
            # 保存视频
            clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            clip.close()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Basic editing failed: {str(e)}")
            raise e
    
    def resize_for_platform(self, video_path: str, platform: str) -> str:
        """
        根据平台调整视频尺寸
        
        Args:
            video_path: 输入视频路径
            platform: 目标平台 ('youtube', 'instagram', 'tiktok', 'twitter')
            
        Returns:
            调整后的视频路径
        """
        try:
            clip = VideoFileClip(video_path)
            output_path = f"temp/resized_{platform}_{os.getpid()}_{hash(video_path)}.mp4"
            
            # 根据平台设置尺寸
            if platform.lower() == 'instagram':
                # Instagram: 1:1 square or 4:5 portrait
                new_size = (1080, 1080)  # Square format
            elif platform.lower() == 'tiktok':
                # TikTok: 9:16 vertical
                new_size = (1080, 1920)  # Vertical format
            elif platform.lower() == 'twitter':
                # Twitter: 16:9 horizontal
                new_size = (1920, 1080)  # Horizontal format
            else:  # 默认YouTube
                # YouTube: 16:9 horizontal
                new_size = (1920, 1080)  # Horizontal format
            
            # 调整视频大小
            resized_clip = clip.resize(new_size)
            resized_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            resized_clip.close()
            clip.close()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Platform resizing failed: {str(e)}")
            raise e
    
    def add_subtitles(self, video_path: str, subtitles: List[Dict]) -> str:
        """
        为视频添加字幕
        
        Args:
            video_path: 输入视频路径
            subtitles: 字幕列表
            
        Returns:
            添加字幕后的新视频路径
        """
        from moviepy.editor import VideoFileClip, CompositeVideoClip, TextClip
        import os
        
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
            position = subtitle.get('position', 'center')
            
            if text:
                # 创建文本剪辑
                txt_clip = TextClip(
                    text, 
                    fontsize=24, 
                    color='white',
                    bg_color='black',
                    font='Arial'
                )
                
                # 设置位置和持续时间
                txt_clip = txt_clip.set_position(('center', 0.8)).set_start(start_time).set_duration(end_time - start_time)
                
                subtitle_clips.append(txt_clip)
        
        # 合成视频和字幕
        if subtitle_clips:
            final_video = CompositeVideoClip([video] + subtitle_clips)
        else:
            final_video = video
        
        # 生成输出文件名
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        output_path = f"outputs/subtitled_{base_name}.mp4"
        
        # 写入文件
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
        
        # 关闭剪辑释放内存
        video.close()
        final_video.close()
        
        # 关闭所有字幕剪辑
        for clip in subtitle_clips:
            clip.close()
        
        return output_path
    
    def add_voiceover(self, video_path: str, voiceover_path: str, volume: float = 0.8) -> str:
        """
        为视频添加配音
        
        Args:
            video_path: 输入视频路径
            voiceover_path: 配音音频路径
            volume: 配音音量
            
        Returns:
            添加配音后的新视频路径
        """
        from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip
        import os
        
        # 创建输出目录
        os.makedirs("outputs", exist_ok=True)
        
        # 加载视频和音频
        video = VideoFileClip(video_path)
        voiceover = AudioFileClip(voiceover_path)
        
        # 调整配音音量
        voiceover = voiceover.volumex(volume)
        
        # 如果配音比视频长，则截断；如果短，则循环或延长
        if voiceover.duration > video.duration:
            voiceover = voiceover.subclip(0, video.duration)
        elif voiceover.duration < video.duration:
            # 重复音频直到达到视频长度（简化处理）
            pass
        
        # 创建复合音频
        original_audio = video.audio
        if original_audio:
            # 混合原音频和配音
            mixed_audio = CompositeAudioClip([original_audio, voiceover])
        else:
            # 如果原视频没有音频，只使用配音
            mixed_audio = voiceover
        
        # 设置混合音频到视频
        final_video = video.set_audio(mixed_audio)
        
        # 生成输出文件名
        base_name = os.path.splitext(os.path.basename(video_path))[0]
        output_path = f"outputs/voiced_{base_name}.mp4"
        
        # 写入文件
        final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
        
        # 关闭剪辑释放内存
        video.close()
        voiceover.close()
        final_video.close()
        
        return output_path