"""
API服务层
整合数据库、缓存和业务逻辑的高层服务
"""
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging
import uuid

# 导入数据库服务
from .database_service import db_service
# 导入缓存管理器
from ..cache.cache_manager import cache_manager
# 导入API密钥服务
from .api_key_service import api_key_service
# 导入任务管理器
from ..core.task_manager import task_manager


class APIService:
    """
    API服务层，提供高层业务逻辑接口
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.db_service = db_service
        self.cache = cache_manager
        self.api_key_service = api_key_service
        self.task_manager = task_manager
    
    def create_user(self, username: str, email: str, settings: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """
        创建用户
        
        Args:
            username: 用户名
            email: 邮箱
            settings: 用户设置
            
        Returns:
            创建的用户信息，失败时返回None
        """
        try:
            # 检查缓存
            cache_key = f"user_by_username:{username}"
            cached_user = self.cache.get(cache_key)
            if cached_user:
                return cached_user
            
            # 创建用户
            user = self.db_service.create_user(username, email, settings)
            
            # 缓存结果
            if user:
                self.cache.set(cache_key, user, ttl=3600)  # 缓存1小时
            
            return user
        except Exception as e:
            self.logger.error(f"Error creating user: {str(e)}")
            return None
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """
        根据用户名获取用户
        
        Args:
            username: 用户名
            
        Returns:
            用户信息，不存在时返回None
        """
        try:
            # 检查缓存
            cache_key = f"user_by_username:{username}"
            cached_user = self.cache.get(cache_key)
            if cached_user:
                return cached_user
            
            # 从数据库获取
            user = self.db_service.get_user_by_username(username)
            
            # 缓存结果
            if user:
                self.cache.set(cache_key, user, ttl=3600)  # 缓存1小时
            
            return user
        except Exception as e:
            self.logger.error(f"Error getting user by username: {str(e)}")
            return None
    
    def create_video_record(self, user_id: int, filename: str, original_filename: str, 
                           file_path: str, file_size: int, duration: float = None, 
                           resolution: str = None, fps: float = None, format: str = None,
                           metadata: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
        """
        创建视频记录
        
        Args:
            user_id: 用户ID
            filename: 存储文件名
            original_filename: 原始文件名
            file_path: 文件路径
            file_size: 文件大小
            duration: 视频时长
            resolution: 分辨率
            fps: 帧率
            format: 文件格式
            metadata: 元数据
            
        Returns:
            创建的视频记录信息，失败时返回None
        """
        try:
            video = self.db_service.create_video_record(
                user_id, filename, original_filename, file_path, file_size,
                duration, resolution, fps, format, metadata
            )
            
            # 清除相关缓存
            self.cache.delete(f"user_videos:{user_id}")
            
            return video
        except Exception as e:
            self.logger.error(f"Error creating video record: {str(e)}")
            return None
    
    def get_user_videos(self, user_id: int, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """
        获取用户的所有视频
        
        Args:
            user_id: 用户ID
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            视频列表
        """
        try:
            # 检查缓存
            cache_key = f"user_videos:{user_id}:{limit}:{offset}"
            cached_videos = self.cache.get(cache_key)
            if cached_videos:
                return cached_videos
            
            # 从数据库获取
            videos = self.db_service.get_user_videos(user_id, limit, offset)
            
            # 缓存结果
            self.cache.set(cache_key, videos, ttl=600)  # 缓存10分钟
            
            return videos
        except Exception as e:
            self.logger.error(f"Error getting user videos: {str(e)}")
            return []
    
    def create_task(self, user_id: int, video_id: int, task_type: str, 
                   parameters: Optional[Dict] = None, priority: int = 1) -> Optional[str]:
        """
        创建任务
        
        Args:
            user_id: 用户ID
            video_id: 视频ID
            task_type: 任务类型
            parameters: 任务参数
            priority: 优先级
            
        Returns:
            任务ID，失败时返回None
        """
        try:
            # 将参数添加到任务参数中
            full_params = {
                'user_id': user_id,
                'video_id': video_id,
                'priority': priority,
                **(parameters or {})
            }
            
            # 创建任务记录
            task_id = self.task_manager.create_task(
                task_type=task_type,
                params=full_params
            )
            
            # 缓存任务相关信息
            task_cache_key = f"task_params:{task_id}"
            self.cache.set(task_cache_key, full_params, ttl=86400)  # 缓存24小时
            
            return task_id
        except Exception as e:
            self.logger.error(f"Error creating task: {str(e)}")
            return None
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务状态信息
        """
        try:
            # 检查缓存
            cache_key = f"task_status:{task_id}"
            cached_status = self.cache.get(cache_key)
            if cached_status:
                return cached_status
            
            # 从任务管理器获取
            status = self.task_manager.get_task_status(task_id)
            
            # 缓存结果（短期缓存，因为状态经常变化）
            if 'error' not in status:
                self.cache.set(cache_key, status, ttl=30)  # 缓存30秒
            
            return status
        except Exception as e:
            self.logger.error(f"Error getting task status: {str(e)}")
            return {'error': f'Error getting task status: {str(e)}'}
    
    def get_available_api_keys(self, model_type: str) -> List[Dict[str, Any]]:
        """
        获取指定模型类型的可用API密钥
        
        Args:
            model_type: 模型类型
            
        Returns:
            可用密钥列表
        """
        try:
            # 检查缓存
            cache_key = f"api_keys:{model_type}"
            cached_keys = self.cache.get(cache_key)
            if cached_keys:
                return cached_keys
            
            # 从API密钥服务获取
            keys = self.api_key_service.get_available_keys(model_type)
            
            # 缓存结果
            self.cache.set(cache_key, keys, ttl=300)  # 缓存5分钟
            
            return keys
        except Exception as e:
            self.logger.error(f"Error getting available API keys: {str(e)}")
            return []
    
    def get_api_key_for_model(self, model_type: str, strategy: str = "round_robin") -> Optional[str]:
        """
        为指定模型获取API密钥
        
        Args:
            model_type: 模型类型
            strategy: 选择策略
            
        Returns:
            API密钥，如果没有可用密钥则返回None
        """
        try:
            key_info = self.api_key_service.get_key_for_model(model_type, strategy)
            return key_info.key if key_info else None
        except Exception as e:
            self.logger.error(f"Error getting API key for model {model_type}: {str(e)}")
            return None
    
    def update_task_progress(self, task_id: str, progress: int, result_data: Optional[Dict] = None) -> bool:
        """
        更新任务进度
        
        Args:
            task_id: 任务ID
            progress: 进度百分比
            result_data: 结果数据
            
        Returns:
            是否更新成功
        """
        try:
            success = self.task_manager.update_progress(task_id, progress, result_data=result_data)
            
            # 清除缓存的状态
            self.cache.delete(f"task_status:{task_id}")
            
            return success
        except Exception as e:
            self.logger.error(f"Error updating task progress: {str(e)}")
            return False
    
    def complete_task(self, task_id: str, result: Any = None) -> bool:
        """
        完成任务
        
        Args:
            task_id: 任务ID
            result: 任务结果
            
        Returns:
            是否完成成功
        """
        try:
            success = self.task_manager.complete_task(task_id, result)
            
            # 清除缓存的状态
            self.cache.delete(f"task_status:{task_id}")
            self.cache.delete(f"task_params:{task_id}")
            
            return success
        except Exception as e:
            self.logger.error(f"Error completing task: {str(e)}")
            return False
    
    def fail_task(self, task_id: str, error_message: str) -> bool:
        """
        标记任务失败
        
        Args:
            task_id: 任务ID
            error_message: 错误信息
            
        Returns:
            是否标记成功
        """
        try:
            success = self.task_manager.fail_task(task_id, error_message)
            
            # 清除缓存的状态
            self.cache.delete(f"task_status:{task_id}")
            self.cache.delete(f"task_params:{task_id}")
            
            return success
        except Exception as e:
            self.logger.error(f"Error failing task: {str(e)}")
            return False
    
    def get_system_stats(self) -> Dict[str, Any]:
        """
        获取系统统计信息
        
        Returns:
            系统统计信息
        """
        try:
            stats = {
                'timestamp': datetime.now().isoformat(),
                'api_keys': {},
                'tasks': {}
            }
            
            # 获取API密钥统计
            for model_type in ['openai', 'gemini', 'qwen', 'minmax', 'kimi', 'elevenlabs']:
                keys = self.get_available_api_keys(model_type)
                stats['api_keys'][model_type] = {
                    'total': len(keys),
                    'active': len([k for k in keys if k['is_active']]),
                    'total_quota': sum(k['quota_remaining'] for k in keys),
                }
            
            # TODO: 获取任务统计信息
            # 这里可以添加任务统计逻辑
            
            return stats
        except Exception as e:
            self.logger.error(f"Error getting system stats: {str(e)}")
            return {'error': f'Error getting system stats: {str(e)}'}


# 全局API服务实例
api_service = APIService()