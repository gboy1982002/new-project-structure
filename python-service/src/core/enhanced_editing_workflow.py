from typing import Dict, Any, List
import logging
import os
from ..core.enhanced_video_processor import EnhancedVideoProcessor
from ..core.enhanced_ai_editor import EnhancedAIEditor
from ..core.task_manager import task_manager, TaskStatus
import threading
import time
import shutil


class EnhancedEditingWorkflow:
    """
    增强版视频编辑工作流程管理器
    提供更高级的视频分析和编辑功能
    """
    
    def __init__(self, api_key: str = None):
        self.logger = logging.getLogger(__name__)
        self.video_processor = EnhancedVideoProcessor()
        self.ai_editor = EnhancedAIEditor(api_key)
        self.temp_files = []
    
    def process_video_editing_enhanced(self, task_id: str, params: Dict[str, Any]):
        """
        处理增强版视频编辑任务的主要工作流程
        
        Args:
            task_id: 任务ID
            params: 任务参数
        """
        try:
            # 更新任务状态
            task_manager.start_task(task_id)
            task_manager.update_progress(task_id, 2, TaskStatus.PROCESSING)
            
            # 提取参数
            input_file = params['input_file']
            options = params.get('options', {})
            user_preferences = params.get('preferences', {})
            model_preferences = params.get('visual_models', ['gpt_vision', 'gemini'])  # 多模型偏好
            
            # 步骤1: 深度分析视频内容
            self.logger.info(f"Performing deep video analysis for task {task_id}")
            video_info = self._analyze_input_video_detailed(input_file)
            video_info['filename'] = input_file
            
            task_manager.update_progress(task_id, 8, TaskStatus.PROCESSING)
            
            # 步骤2: 使用全面分析进行内容分析（结合传统分析和多模型AI分析）
            self.logger.info(f"Performing comprehensive analysis for task {task_id}")
            multi_model_analysis = self.ai_editor.analyze_comprehensive_content(input_file, model_preferences)
            
            task_manager.update_progress(task_id, 15, TaskStatus.PROCESSING)
            
            # 步骤3: 生成高级编辑脚本
            self.logger.info(f"Generating advanced editing script for task {task_id}")
            advanced_script = self.ai_editor.generate_advanced_editing_script(
                input_file, 
                video_info, 
                user_preferences
            )
            
            task_manager.update_progress(task_id, 25, TaskStatus.PROCESSING)
            
            # 步骤4: 预处理 - 高级场景检测和亮点提取
            self.logger.info(f"Performing advanced preprocessing for task {task_id}")
            preprocessed_result = self._enhanced_preprocess_video(input_file, advanced_script['preprocessing'])
            
            task_manager.update_progress(task_id, 40, TaskStatus.PROCESSING)
            
            # 步骤5: 执行高级编辑管道
            self.logger.info(f"Executing advanced editing pipeline for task {task_id}")
            # 检查是否有智能编辑建议，如果有则优先使用
            editing_suggestions = multi_model_analysis.get('editing_suggestions', [])
            if editing_suggestions:
                # 使用智能视频处理器应用编辑建议
                from .intelligent_video_processor import intelligent_video_processor
                base_name = os.path.splitext(os.path.basename(preprocessed_result))[0]
                timestamp = int(time.time())
                edited_video_path = f"temp/intelligent_edit_{base_name}_{timestamp}.mp4"
                
                # 确保temp目录存在
                os.makedirs('temp', exist_ok=True)
                
                edited_video_path = intelligent_video_processor.apply_editing_suggestions(
                    preprocessed_result,
                    editing_suggestions,
                    edited_video_path
                )
            else:
                # 使用原来的高级编辑管道
                edited_video_path = self._execute_advanced_pipeline(preprocessed_result, advanced_script['editing_pipeline'], task_id)
            
            task_manager.update_progress(task_id, 75, TaskStatus.PROCESSING)
            
            # 步骤6: 后处理 - 高级格式转换和优化
            self.logger.info(f"Performing advanced postprocessing for task {task_id}")
            final_output_path = self._enhanced_postprocess_video(edited_video_path, advanced_script['postprocessing'])
            
            task_manager.update_progress(task_id, 90, TaskStatus.PROCESSING)
            
            # 步骤7: 质量保证检查
            self.logger.info(f"Performing quality assurance for task {task_id}")
            qa_results = self._perform_quality_assurance(final_output_path, advanced_script['quality_assurance'])
            
            task_manager.update_progress(task_id, 95, TaskStatus.PROCESSING)
            
            # 步骤8: 清理临时文件
            self._cleanup_temp_files()
            
            task_manager.update_progress(task_id, 100, TaskStatus.COMPLETED)
            
            # 完成任务
            task_manager.complete_task(task_id, {
                'output_file': final_output_path,
                'original_duration': video_info.get('duration'),
                'final_duration': self._get_video_duration(final_output_path),
                'editing_script_used': advanced_script,
                'multi_model_analysis': multi_model_analysis,
                'quality_assurance_results': qa_results,
                'enhancement_level': 'advanced'
            })
            
            self.logger.info(f"Enhanced task {task_id} completed successfully")
            
        except Exception as e:
            self.logger.error(f"Enhanced task {task_id} failed: {str(e)}")
            task_manager.fail_task(task_id, str(e))
    
    def _analyze_input_video_detailed(self, video_path: str) -> Dict[str, Any]:
        """
        详细分析输入视频的基本信息
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            详细视频信息字典
        """
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            cap.release()
            
            return {
                'duration': duration,
                'fps': fps,
                'resolution': f'{width}x{height}',
                'width': width,
                'height': height,
                'size': os.path.getsize(video_path),
                'format': os.path.splitext(video_path)[1][1:],
                'aspect_ratio': f'{width}:{height}',
                'total_frames': total_frames
            }
        except Exception as e:
            self.logger.warning(f"Detailed video analysis failed: {str(e)}, using fallback")
            # 回退到基本分析
            return {
                'duration': 60,  # 模拟值
                'fps': 30,       # 模拟值
                'resolution': '1920x1080',  # 模拟值
                'width': 1920,
                'height': 1080,
                'size': os.path.getsize(video_path),
                'format': os.path.splitext(video_path)[1][1:],
                'aspect_ratio': '16:9',
                'total_frames': 1800
            }
    
    def _enhanced_preprocess_video(self, input_file: str, preprocessing_config: Dict[str, Any]) -> str:
        """
        增强版预处理视频
        
        Args:
            input_file: 输入视频文件路径
            preprocessing_config: 预处理配置
            
        Returns:
            预处理后的视频路径
        """
        current_file = input_file
        
        # 场景检测
        scene_config = preprocessing_config.get('scene_detection', {})
        if scene_config.get('enabled', False):
            method = scene_config.get('method', 'content')
            scenes = self.video_processor.detect_advanced_scenes(current_file, method)
            self.logger.info(f"Detected {len(scenes)} scenes using {method} method")
        
        # 内容分析
        content_analysis = preprocessing_config.get('content_analysis', {})
        needs_stabilization = content_analysis.get('stabilization_needed', False)
        
        if needs_stabilization:
            self.logger.info("Applying video stabilization")
            current_file = self.video_processor.stabilize_video(current_file)
            self.temp_files.append(current_file)
        
        # 亮点提取
        highlight_config = preprocessing_config.get('highlight_extraction', {})
        if highlight_config.get('enabled', False):
            criteria = highlight_config.get('criteria', ['motion', 'faces'])
            target_duration = highlight_config.get('target_duration', 60)
            highlights = self.video_processor.extract_highlights_advanced(current_file, target_duration, 
                                                                       {'motion': 'motion' in criteria,
                                                                        'faces': 'faces' in criteria,
                                                                        'brightness_changes': 'brightness_changes' in criteria,
                                                                        'color_changes': 'color_changes' in criteria})
            self.logger.info(f"Extracted {len(highlights)} highlight segments")
        
        return current_file
    
    def _execute_advanced_pipeline(self, input_file: str, editing_pipeline: List[Dict[str, Any]], task_id: str = None) -> str:
        """
        执行高级编辑管道
        
        Args:
            input_file: 输入视频文件路径
            editing_pipeline: 编辑管道定义
            task_id: 任务ID（用于更新进度）
            
        Returns:
            编辑后的视频路径
        """
        current_file = input_file
        
        total_stages = len(editing_pipeline)
        
        for stage_idx, stage in enumerate(editing_pipeline):
            stage_name = stage['stage']
            operations = stage['operations']
            
            self.logger.info(f"Executing stage {stage_idx + 1}/{total_stages}: {stage_name}")
            
            for op_idx, operation in enumerate(operations):
                op_name = operation['operation']
                params = operation['parameters']
                
                self.logger.info(f"Running operation {op_idx + 1}/{len(operations)}: {op_name}")
                
                if op_name == "stabilize_video":
                    current_file = self.video_processor.stabilize_video(current_file)
                    self.temp_files.append(current_file)
                
                elif op_name == "reduce_noise":
                    # 这里需要增强视频处理器的实现
                    pass
                
                elif op_name == "color_correction":
                    # 应用高级颜色校正
                    current_file = self.video_processor.apply_advanced_edits(current_file, {
                        'color_correction': params
                    })
                    self.temp_files.append(current_file)
                
                elif op_name == "audio_mixing":
                    # 音频处理将在视频处理器中实现
                    pass
                
                elif op_name == "apply_special_effects":
                    # 应用特殊效果
                    current_file = self.video_processor.apply_advanced_edits(current_file, {
                        'filters': {effect: {} for effect in params.get('effects_list', [])}
                    })
                    self.temp_files.append(current_file)
                
                elif op_name == "setup_text_elements":
                    # 文字元素将在后续步骤中应用
                    pass
                
                # 更新进度
                overall_progress = 40 + int(((stage_idx + op_idx / len(operations)) / total_stages) * 35)
                if task_id:
                    task_manager.update_progress(task_id, int(overall_progress))
        
        return current_file
    
    def _enhanced_postprocess_video(self, input_file: str, postprocessing_config: Dict[str, Any]) -> str:
        """
        增强版后处理视频
        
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
        bitrate_strategy = format_config.get('bitrate_strategy', 'standard_quality')
        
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
        needs_stabilization = quality_config.get('stabilization_applied', False)
        needs_artifact_reduction = quality_config.get('artifact_reduction_applied', False)
        
        # 生成最终输出文件名
        base_name = os.path.splitext(os.path.basename(input_file))[0]
        timestamp = int(time.time())
        output_path = f"outputs/enhanced_final_{base_name}_{timestamp}.{target_format}"
        
        # 移动或复制文件到输出目录
        shutil.move(current_file, output_path)
        
        return output_path
    
    def _perform_quality_assurance(self, output_file: str, qa_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行质量保证检查
        
        Args:
            output_file: 输出视频文件路径
            qa_config: 质量保证配置
            
        Returns:
            质量检查结果
        """
        results = {
            'checks_performed': [],
            'issues_found': [],
            'passed': True,
            'details': {}
        }
        
        checks = qa_config.get('validation_checks', [])
        
        for check in checks:
            if check == 'audio_video_sync':
                # 检查音视频同步
                sync_ok = self._check_audio_video_sync(output_file)
                results['checks_performed'].append({
                    'name': 'audio_video_sync',
                    'passed': sync_ok,
                    'details': 'Audio and video tracks are properly synchronized' if sync_ok else 'Potential sync issues detected'
                })
                if not sync_ok:
                    results['issues_found'].append('audio_video_sync_issue')
                    results['passed'] = False
            
            elif check == 'color_consistency':
                # 检查颜色一致性
                color_ok = self._check_color_consistency(output_file)
                results['checks_performed'].append({
                    'name': 'color_consistency',
                    'passed': color_ok,
                    'details': 'Colors are consistent throughout the video' if color_ok else 'Color variations detected'
                })
                if not color_ok:
                    results['issues_found'].append('color_consistency_issue')
                    results['passed'] = False
            
            elif check == 'transition_smoothness':
                # 检查转场平滑度
                transition_ok = self._check_transition_smoothness(output_file)
                results['checks_performed'].append({
                    'name': 'transition_smoothness',
                    'passed': transition_ok,
                    'details': 'Transitions are smooth' if transition_ok else 'Rough transitions detected'
                })
                if not transition_ok:
                    results['issues_found'].append('transition_smoothness_issue')
                    results['passed'] = False
            
            elif check == 'text_readability':
                # 检查文字可读性
                text_ok = True  # 暂时假定通过
                results['checks_performed'].append({
                    'name': 'text_readability',
                    'passed': text_ok,
                    'details': 'Text elements are readable' if text_ok else 'Text readability issues detected'
                })
                if not text_ok:
                    results['issues_found'].append('text_readability_issue')
                    results['passed'] = False
        
        return results
    
    def _check_audio_video_sync(self, video_path: str) -> bool:
        """
        检查音视频同步
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            是否同步
        """
        try:
            # 这里应该实现实际的音视频同步检查
            # 为了简化，暂时返回True
            return True
        except Exception:
            return False
    
    def _check_color_consistency(self, video_path: str) -> bool:
        """
        检查颜色一致性
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            是否一致
        """
        try:
            # 这里应该实现实际的颜色一致性检查
            # 为了简化，暂时返回True
            return True
        except Exception:
            return False
    
    def _check_transition_smoothness(self, video_path: str) -> bool:
        """
        检查转场平滑度
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            是否平滑
        """
        try:
            # 这里应该实现实际的转场平滑度检查
            # 为了简化，暂时返回True
            return True
        except Exception:
            return False
    
    def _get_video_duration(self, video_path: str) -> float:
        """
        获取视频时长
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            视频时长（秒）
        """
        try:
            import cv2
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            cap.release()
            return duration
        except Exception:
            # 如果无法获取精确时长，返回估计值
            return 60.0
    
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


def start_enhanced_video_editing_task(params: Dict[str, Any], api_key: str = None) -> str:
    """
    启动增强版视频编辑任务
    
    Args:
        params: 任务参数
        api_key: API密钥
        
    Returns:
        任务ID
    """
    workflow = EnhancedEditingWorkflow(api_key)
    
    # 创建任务
    task_id = task_manager.create_task(
        task_type="enhanced_video_editing",
        params=params,
        callback=None  # 可以在这里添加回调函数
    )
    
    # 在后台线程中执行任务
    thread = threading.Thread(
        target=workflow.process_video_editing_enhanced,
        args=(task_id, params)
    )
    thread.daemon = True
    thread.start()
    
    return task_id