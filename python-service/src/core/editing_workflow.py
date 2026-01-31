from typing import Dict, Any, List
import logging
import os
try:
    from .video_processor import VideoProcessor
except ImportError:
    # 如果无法导入完整版，使用简化版
    from .video_processor_simple import VideoProcessor
from .ai_editor import AIEditor
from .task_manager import task_manager, TaskStatus
import threading
import time


class EditingWorkflow:
    """
    视频编辑工作流程管理器
    协调各个组件完成完整的视频编辑任务
    """
    
    def __init__(self, api_key: str = None):
        self.logger = logging.getLogger(__name__)
        self.video_processor = VideoProcessor()
        self.ai_editor = AIEditor(api_key)
        self.temp_files = []
    
    def process_video_editing(self, task_id: str, params: Dict[str, Any]):
        """
        处理视频编辑任务的主要工作流程
        
        Args:
            task_id: 任务ID
            params: 任务参数
        """
        try:
            # 更新任务状态
            task_manager.start_task(task_id)
            task_manager.update_progress(task_id, 5, TaskStatus.PROCESSING)
            
            # 提取参数
            input_file = params['input_file']
            options = params.get('options', {})
            user_preferences = params.get('preferences', {})
            
            # 步骤1: 分析视频内容
            self.logger.info(f"Analyzing video content for task {task_id}")
            video_info = self._analyze_input_video(input_file)
            video_info['filename'] = input_file
            
            task_manager.update_progress(task_id, 15, TaskStatus.PROCESSING)
            
            # 步骤2: 使用AI生成编辑脚本
            self.logger.info(f"Generating editing script for task {task_id}")
            editing_script = self.ai_editor.generate_editing_script(video_info, user_preferences)
            
            task_manager.update_progress(task_id, 25, TaskStatus.PROCESSING)
            
            # 步骤2.5: 根据分析结果增强编辑脚本
            self.logger.info(f"Enhancing editing script with additional analysis for task {task_id}")
            audio_analysis = self.ai_editor.analyze_audio_content(input_file)
            
            # 检查用户偏好或系统设置来决定使用哪个视觉分析模型
            model_preference = params.get('visual_model', 'gpt_vision')  # 默认使用GPT-Vision
            # 其他选项包括: 'gemini', 'qwen', 'minmax', 'kimi'
            visual_analysis = self.ai_editor.analyze_visual_content(input_file, model_preference)
            
            editing_script = self._enhance_script_with_analysis(
                editing_script, 
                audio_analysis, 
                visual_analysis
            )
            
            task_manager.update_progress(task_id, 30, TaskStatus.PROCESSING)
            
            # 步骤3: 预处理 - 场景检测和亮点提取
            self.logger.info(f"Performing preprocessing for task {task_id}")
            preprocessed_result = self._preprocess_video(input_file, editing_script['preprocessing'])
            
            task_manager.update_progress(task_id, 40, TaskStatus.PROCESSING)
            
            # 步骤4: 执行主要编辑步骤
            self.logger.info(f"Executing editing steps for task {task_id}")
            edited_video_path = self._execute_editing_steps(preprocessed_result, editing_script['editing_steps'], task_id)
            
            task_manager.update_progress(task_id, 80, TaskStatus.PROCESSING)
            
            # 步骤5: 后处理 - 格式转换和优化
            self.logger.info(f"Performing postprocessing for task {task_id}")
            final_output_path = self._postprocess_video(edited_video_path, editing_script['postprocessing'])
            
            task_manager.update_progress(task_id, 95, TaskStatus.PROCESSING)
            
            # 步骤6: 清理临时文件
            self._cleanup_temp_files()
            
            task_manager.update_progress(task_id, 100, TaskStatus.PROCESSING)
            
            # 完成任务
            task_manager.complete_task(task_id, {
                'output_file': final_output_path,
                'original_duration': video_info.get('duration'),
                'final_duration': self._get_video_duration(final_output_path),
                'editing_script_used': editing_script
            })
            
            self.logger.info(f"Task {task_id} completed successfully")
            
        except Exception as e:
            self.logger.error(f"Task {task_id} failed: {str(e)}")
            task_manager.fail_task(task_id, str(e))
    
    def _analyze_input_video(self, video_path: str) -> Dict[str, Any]:
        """
        分析输入视频的基本信息
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频信息字典
        """
        # 使用视频处理器获取视频信息
        # 如果视频处理器有获取基本信息的方法则使用，否则返回默认值
        return {
            'duration': 60,  # 模拟值
            'fps': 30,       # 模拟值
            'resolution': '1920x1080',  # 模拟值
            'size': os.path.getsize(video_path),
            'format': os.path.splitext(video_path)[1][1:]
        }
    
    def _preprocess_video(self, input_file: str, preprocessing_config: Dict[str, Any]) -> str:
        """
        预处理视频
        
        Args:
            input_file: 输入视频文件路径
            preprocessing_config: 预处理配置
            
        Returns:
            预处理后的视频路径
        """
        # 如果不需要预处理，直接返回原文件
        if not preprocessing_config.get('scene_detection', {}).get('enabled', False):
            return input_file
        
        # 执行场景检测
        threshold = preprocessing_config['scene_detection'].get('threshold', 0.3)
        scenes = self.video_processor.detect_scenes(input_file, threshold)
        
        # 根据需要可以进一步处理场景信息
        self.logger.info(f"Detected {len(scenes)} scenes in video")
        
        # 如果需要提取亮点
        if preprocessing_config.get('highlight_extraction', {}).get('enabled', False):
            target_duration = preprocessing_config['highlight_extraction'].get('target_duration', 60)
            highlights = self.video_processor.extract_highlights(input_file, target_duration)
            self.logger.info(f"Extracted {len(highlights)} highlight segments")
        
        return input_file  # 对于这个实现，我们仍然返回原文件，但已收集了分析信息
    
    def _execute_editing_steps(self, input_file: str, editing_steps: List[Dict[str, Any]], task_id: str = None) -> str:
        """
        执行编辑步骤
        
        Args:
            input_file: 输入视频文件路径
            editing_steps: 编辑步骤列表
            
        Returns:
            编辑后的视频路径
        """
        current_file = input_file
        
        for i, step in enumerate(editing_steps):
            step_type = step['step']
            params = step['params']
            
            self.logger.info(f"Executing step {i+1}/{len(editing_steps)}: {step_type}")
            
            if step_type == "apply_color_correction":
                if params.get('apply_auto_correction', False):
                    # 使用视频处理器进行颜色校正
                    current_file = self.video_processor.apply_basic_edits(current_file, {
                        'color_correction': params
                    })
            
            elif step_type == "adjust_audio":
                # 使用视频处理器进行音频处理
                current_file = self.video_processor.apply_basic_edits(current_file, {
                    'audio_processing': params
                })
            
            elif step_type == "add_transitions":
                # 使用视频处理器添加转场效果
                current_file = self.video_processor.apply_basic_edits(current_file, {
                    'transitions': params
                })
            
            elif step_type == "add_subtitles":
                # 使用视频处理器添加字幕
                subtitles = params.get('subtitles', [])
                if subtitles:
                    current_file = self.video_processor.add_subtitles(current_file, subtitles)
            
            elif step_type == "add_voiceover":
                # 使用视频处理器添加配音
                # 这需要先生成配音音频文件，这里简化处理
                pass
            
            # 更新进度
            progress = 40 + int((i + 1) / len(editing_steps) * 40)
            # 更新进度
            progress = 40 + int((i + 1) / len(editing_steps) * 40)
            if task_id:  # 如果提供了task_id，更新进度
                task_manager.update_progress(task_id, progress)
        
        return current_file
    
    def _postprocess_video(self, input_file: str, postprocessing_config: Dict[str, Any]) -> str:
        """
        后处理视频
        
        Args:
            input_file: 输入视频文件路径
            postprocessing_config: 后处理配置
            
        Returns:
            最终输出视频路径
        """
        current_file = input_file
        
        # 格式转换
        format_config = postprocessing_config.get('format_conversion', {})
        target_format = format_config.get('format', 'mp4')
        aspect_ratio = format_config.get('aspect_ratio', '16:9')
        
        # 根据宽高比调整视频尺寸
        if aspect_ratio == '1:1':
            # 1:1 方形
            current_file = self.video_processor.resize_for_platform(current_file, 'instagram')
        elif aspect_ratio == '9:16':
            # 9:16 竖屏
            current_file = self.video_processor.resize_for_platform(current_file, 'tiktok')
        elif aspect_ratio == '16:9':
            # 16:9 横屏
            current_file = self.video_processor.resize_for_platform(current_file, 'youtube')
        
        # 质量优化
        quality_config = postprocessing_config.get('quality_optimization', {})
        if quality_config.get('resolution_preservation', True):
            # 保持分辨率
            pass
        
        # 生成最终输出文件名
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        output_path = f"outputs/final_{base_name}_{int(time.time())}.{target_format}"
        
        # 移动或复制文件到输出目录
        import shutil
        shutil.move(current_file, output_path)
        
        return output_path
    
    def _adjust_color_temperature(self, img, temp_change):
        """
        调整图像的色温（简化版）
        
        Args:
            img: 图像数组
            temp_change: 色温变化值
            
        Returns:
            调整后的图像数组
        """
        # 简化的色温调整 - 实际实现将在完整版视频处理器中
        return img
    
    def _increase_saturation(self, img, saturation_factor):
        """
        增加图像饱和度（简化版）
        
        Args:
            img: 图像数组
            saturation_factor: 饱和度因子
            
        Returns:
            调整后的图像数组
        """
        # 简化的饱和度调整 - 实际实现将在完整版视频处理器中
        return img
    
    def _enhance_script_with_analysis(self, editing_script: Dict[str, Any], 
                                   audio_analysis: Dict[str, Any], 
                                   visual_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据音频和视觉分析结果增强编辑脚本
        
        Args:
            editing_script: 原始编辑脚本
            audio_analysis: 音频分析结果
            visual_analysis: 视觉分析结果
            
        Returns:
            增强后的编辑脚本
        """
        enhanced_script = editing_script.copy()
        
        # 如果音频分析成功，添加字幕信息
        if audio_analysis.get('success', False) and audio_analysis.get('text'):
            # 生成字幕
            subtitles = self.ai_editor.generate_subtitles(audio_analysis)
            if subtitles:
                enhanced_script['subtitles'] = {
                    'enabled': True,
                    'subtitles': subtitles
                }
                
                # 添加字幕到编辑步骤
                enhanced_script['editing_steps'].append({
                    'step': 'add_subtitles',
                    'params': {
                        'subtitles': subtitles,
                        'style': {
                            'font_size': 'medium',
                            'color': 'white',
                            'position': 'bottom'
                        }
                    }
                })
        
        # 如果视觉分析成功，可以调整编辑风格
        if visual_analysis.get('success', False):
            description = visual_analysis.get('description', '').lower()
            
            # 根据场景内容调整编辑风格
            if 'indoor' in description or 'interior' in description:
                enhanced_script['editing_style'] = 'calming'
            elif 'outdoor' in description or 'nature' in description or 'landscape' in description:
                enhanced_script['editing_style'] = 'dynamic'
            elif 'crowd' in description or 'people' in description:
                enhanced_script['editing_style'] = 'social'
        
        # 如果有语音内容，考虑添加配音
        if audio_analysis.get('text') and len(audio_analysis['text']) > 50:  # 如果有足够内容
            # 生成配音脚本
            voiceover_script = self.ai_editor.generate_voiceover_script(
                enhanced_script.get('metadata', {}), 
                audio_analysis
            )
            
            enhanced_script['voice_narration'] = {
                'enabled': True,
                'script': voiceover_script,
                'voice_settings': {
                    'style': 'professional',
                    'speed': 1.0
                }
            }
        
        return enhanced_script
    
    def _get_video_duration(self, video_path: str) -> float:
        """
        获取视频时长
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频时长（秒）
        """
        # 模拟返回一个时长值，实际实现会根据需要使用适当的库
        return 60.0  # 模拟值
    
    def _cleanup_temp_files(self):
        """
        清理临时文件
        """
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception as e:
                self.logger.warning(f"Failed to remove temp file {temp_file}: {str(e)}")
        
        self.temp_files = []


def start_video_editing_task(params: Dict[str, Any], api_key: str = None) -> str:
    """
    启动视频编辑任务
    
    Args:
        params: 任务参数
        api_key: API密钥
        
    Returns:
        任务ID
    """
    workflow = EditingWorkflow(api_key)
    
    # 创建任务
    task_id = task_manager.create_task(
        task_type="video_editing",
        params=params,
        callback=None  # 可以在这里添加回调函数
    )
    
    # 在后台线程中执行任务
    thread = threading.Thread(
        target=workflow.process_video_editing,
        args=(task_id, params)
    )
    thread.daemon = True
    thread.start()
    
    return task_id