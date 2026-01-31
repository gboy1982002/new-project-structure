"""
音频分析的简化替代实现
当librosa不可用时提供基本的音频分析功能
"""
import numpy as np
import os
from moviepy.editor import VideoFileClip
from typing import Dict, Any


def load_audio_stub(video_path: str) -> tuple:
    """
    模拟librosa.load功能，使用moviepy进行基本音频处理
    """
    try:
        # 使用moviepy加载视频
        clip = VideoFileClip(video_path)
        
        if clip.audio is None:
            # 如果没有音频，返回空数组和默认采样率
            return np.array([]), 22050
        
        # 提取音频样本
        audio_samples = clip.audio.to_soundarray()
        
        # 如果是立体声，转换为单声道
        if len(audio_samples.shape) > 1:
            audio_samples = np.mean(audio_samples, axis=1)
        
        # 默认采样率
        sample_rate = 22050  # moviepy默认采样率
        
        clip.close()
        
        return audio_samples.astype(np.float32), sample_rate
        
    except Exception as e:
        print(f"Error loading audio: {e}")
        return np.array([]), 22050


def get_duration_stub(y: np.ndarray, sr: int) -> float:
    """
    模拟librosa.get_duration功能
    """
    if len(y) == 0:
        return 0.0
    return len(y) / sr


def feature_rms_stub(y: np.ndarray) -> np.ndarray:
    """
    模拟librosa.feature.rms功能
    """
    # 简单的RMS计算
    window_size = 2048
    hop_length = 512
    
    # 计算RMS能量
    rms = []
    for i in range(0, len(y) - window_size, hop_length):
        frame = y[i:i + window_size]
        rms_val = np.sqrt(np.mean(frame ** 2))
        rms.append(rms_val)
    
    return np.array(rms)


def beat_track_stub(y: np.ndarray, sr: int) -> tuple:
    """
    模拟librosa.beat.beat_track功能
    """
    # 简单的节拍追踪模拟
    # 这里返回一个默认值
    return 120.0, []  # 默认120 BPM


def feature_chroma_stft_stub(y: np.ndarray, sr: int) -> np.ndarray:
    """
    模拟librosa.feature.chroma_stft功能
    """
    # 返回一个简单的色度特征矩阵
    # 这里我们返回一个固定的矩阵作为占位符
    return np.random.rand(12, 100)  # 12个音调类，100个时间帧


def feature_spectral_centroid_stub(y: np.ndarray, sr: int) -> np.ndarray:
    """
    模拟librosa.feature.spectral_centroid功能
    """
    # 计算频谱质心的简化版本
    # 这里返回一个随机数组作为占位符
    window_size = 2048
    hop_length = 512
    centroids = []
    
    for i in range(0, len(y) - window_size, hop_length):
        frame = y[i:i + window_size]
        # 简单的频谱质心计算
        magnitude_spectrum = np.abs(np.fft.fft(frame))
        freqs = np.fft.fftfreq(len(frame), d=1/sr)
        centroid = np.sum(freqs * magnitude_spectrum) / np.sum(magnitude_spectrum)
        centroids.append(abs(centroid))
    
    return np.array(centroids)