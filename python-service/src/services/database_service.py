"""
数据库服务层
提供业务逻辑与数据库之间的抽象层
"""
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from datetime import datetime
import uuid
import logging
from sqlalchemy.orm import Session

# 导入数据库相关组件
from ..database.database import get_db, init_database
from ..database.models import User, Video, Task, APIKey
from ..database.dao import UserDAO, VideoDAO, TaskDAO, APIKeyDAO


class DatabaseService:
    """
    数据库服务层，提供高层次的业务操作接口
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # 初始化数据库
        init_database()
    
    @contextmanager
    def get_session(self) -> Session:
        """
        获取数据库会话的上下文管理器
        """
        with get_db() as db:
            yield db
    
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
            with self.get_session() as db:
                user_dao = UserDAO(db)
                user = user_dao.create_user(username, email, settings)
                db.commit()
                
                return {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'created_at': user.created_at.isoformat() if user.created_at else None,
                    'settings': user.settings
                }
        except Exception as e:
            self.logger.error(f"Error creating user: {str(e)}")
            return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            用户信息，不存在时返回None
        """
        try:
            with self.get_session() as db:
                user_dao = UserDAO(db)
                user = user_dao.get_user_by_id(user_id)
                
                if user:
                    return {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'created_at': user.created_at.isoformat() if user.created_at else None,
                        'updated_at': user.updated_at.isoformat() if user.updated_at else None,
                        'is_active': user.is_active,
                        'settings': user.settings
                    }
                return None
        except Exception as e:
            self.logger.error(f"Error getting user by ID: {str(e)}")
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
            with self.get_session() as db:
                user_dao = UserDAO(db)
                user = user_dao.get_user_by_username(username)
                
                if user:
                    return {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'created_at': user.created_at.isoformat() if user.created_at else None,
                        'updated_at': user.updated_at.isoformat() if user.updated_at else None,
                        'is_active': user.is_active,
                        'settings': user.settings
                    }
                return None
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
            with self.get_session() as db:
                video_dao = VideoDAO(db)
                video = video_dao.create_video(
                    user_id, filename, original_filename, file_path, 
                    file_size, duration, resolution, fps, format, metadata
                )
                db.commit()
                
                return {
                    'id': video.id,
                    'user_id': video.user_id,
                    'filename': video.filename,
                    'original_filename': video.original_filename,
                    'file_path': video.file_path,
                    'file_size': video.file_size,
                    'duration': video.duration,
                    'resolution': video.resolution,
                    'fps': video.fps,
                    'format': video.format,
                    'upload_time': video.upload_time.isoformat() if video.upload_time else None,
                    'status': video.status,
                    'metadata': video.metadata
                }
        except Exception as e:
            self.logger.error(f"Error creating video record: {str(e)}")
            return None
    
    def get_video_by_id(self, video_id: int) -> Optional[Dict[str, Any]]:
        """
        根据ID获取视频记录
        
        Args:
            video_id: 视频ID
            
        Returns:
            视频记录信息，不存在时返回None
        """
        try:
            with self.get_session() as db:
                video_dao = VideoDAO(db)
                video = video_dao.get_video_by_id(video_id)
                
                if video:
                    return {
                        'id': video.id,
                        'user_id': video.user_id,
                        'filename': video.filename,
                        'original_filename': video.original_filename,
                        'file_path': video.file_path,
                        'file_size': video.file_size,
                        'duration': video.duration,
                        'resolution': video.resolution,
                        'fps': video.fps,
                        'format': video.format,
                        'upload_time': video.upload_time.isoformat() if video.upload_time else None,
                        'status': video.status,
                        'metadata': video.metadata
                    }
                return None
        except Exception as e:
            self.logger.error(f"Error getting video by ID: {str(e)}")
            return None
    
    def create_task_record(self, user_id: int, video_id: int, task_type: str, 
                          parameters: Optional[Dict] = None, priority: int = 1) -> Optional[Dict[str, Any]]:
        """
        创建任务记录
        
        Args:
            user_id: 用户ID
            video_id: 视频ID
            task_type: 任务类型
            parameters: 任务参数
            priority: 优先级
            
        Returns:
            创建的任务记录信息，失败时返回None
        """
        try:
            task_id = str(uuid.uuid4())
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                task = task_dao.create_task(task_id, user_id, video_id, task_type, parameters, priority)
                db.commit()
                
                return {
                    'id': task.id,
                    'task_id': task.task_id,
                    'user_id': task.user_id,
                    'video_id': task.video_id,
                    'task_type': task.task_type,
                    'status': task.status,
                    'progress': task.progress,
                    'priority': task.priority,
                    'created_at': task.created_at.isoformat() if task.created_at else None,
                    'updated_at': task.updated_at.isoformat() if task.updated_at else None,
                    'started_at': task.started_at.isoformat() if task.started_at else None,
                    'completed_at': task.completed_at.isoformat() if task.completed_at else None,
                    'error_message': task.error_message,
                    'result_data': task.result_data,
                    'parameters': task.parameters
                }
        except Exception as e:
            self.logger.error(f"Error creating task record: {str(e)}")
            return None
    
    def get_task_by_id(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        根据ID获取任务记录
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务记录信息，不存在时返回None
        """
        try:
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                task = task_dao.get_task_by_id(task_id)
                
                if task:
                    return {
                        'id': task.id,
                        'task_id': task.task_id,
                        'user_id': task.user_id,
                        'video_id': task.video_id,
                        'task_type': task.task_type,
                        'status': task.status,
                        'progress': task.progress,
                        'priority': task.priority,
                        'created_at': task.created_at.isoformat() if task.created_at else None,
                        'updated_at': task.updated_at.isoformat() if task.updated_at else None,
                        'started_at': task.started_at.isoformat() if task.started_at else None,
                        'completed_at': task.completed_at.isoformat() if task.completed_at else None,
                        'error_message': task.error_message,
                        'result_data': task.result_data,
                        'parameters': task.parameters
                    }
                return None
        except Exception as e:
            self.logger.error(f"Error getting task by ID: {str(e)}")
            return None
    
    def update_task_status(self, task_id: str, status: str, progress: int = None) -> bool:
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            status: 新状态
            progress: 进度百分比
            
        Returns:
            更新是否成功
        """
        try:
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                task = task_dao.update_task_status(task_id, status, progress)
                db.commit()
                return task is not None
        except Exception as e:
            self.logger.error(f"Error updating task status: {str(e)}")
            return False
    
    def update_task_progress(self, task_id: str, progress: int, result_data: Optional[Dict] = None) -> bool:
        """
        更新任务进度
        
        Args:
            task_id: 任务ID
            progress: 进度百分比
            result_data: 结果数据
            
        Returns:
            更新是否成功
        """
        try:
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                task = task_dao.update_task_progress(task_id, progress, result_data)
                db.commit()
                return task is not None
        except Exception as e:
            self.logger.error(f"Error updating task progress: {str(e)}")
            return False
    
    def mark_task_failed(self, task_id: str, error_message: str) -> bool:
        """
        标记任务失败
        
        Args:
            task_id: 任务ID
            error_message: 错误信息
            
        Returns:
            更新是否成功
        """
        try:
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                task = task_dao.mark_task_failed(task_id, error_message)
                db.commit()
                return task is not None
        except Exception as e:
            self.logger.error(f"Error marking task as failed: {str(e)}")
            return False
    
    def get_active_api_keys(self, model_type: str) -> List[Dict[str, Any]]:
        """
        获取指定模型类型的活跃API密钥
        
        Args:
            model_type: 模型类型
            
        Returns:
            活跃API密钥列表
        """
        try:
            with self.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                keys = api_key_dao.get_active_keys_by_model(model_type)
                
                return [{
                    'id': key.id,
                    'model_type': key.model_type,
                    'api_key_preview': key.api_key[:10] + '...' if key.api_key else '',
                    'quota_total': key.quota_total,
                    'quota_used': key.quota_used,
                    'quota_remaining': key.quota_remaining,
                    'is_active': key.is_active,
                    'error_count': key.error_count,
                    'last_used': key.last_used.isoformat() if key.last_used else None,
                    'description': key.description
                } for key in keys]
        except Exception as e:
            self.logger.error(f"Error getting active API keys: {str(e)}")
            return []
    
    def update_api_key_usage(self, key_id: int, usage: float, success: bool = True) -> bool:
        """
        更新API密钥使用情况
        
        Args:
            key_id: 密钥ID
            usage: 使用量
            success: 是否成功
            
        Returns:
            更新是否成功
        """
        try:
            with self.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                key = api_key_dao.update_key_quota(key_id, usage, success)
                db.commit()
                return key is not None
        except Exception as e:
            self.logger.error(f"Error updating API key usage: {str(e)}")
            return False
    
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
            with self.get_session() as db:
                video_dao = VideoDAO(db)
                videos = video_dao.get_videos_by_user(user_id, limit, offset)
                
                return [{
                    'id': video.id,
                    'user_id': video.user_id,
                    'filename': video.filename,
                    'original_filename': video.original_filename,
                    'file_path': video.file_path,
                    'file_size': video.file_size,
                    'duration': video.duration,
                    'resolution': video.resolution,
                    'fps': video.fps,
                    'format': video.format,
                    'upload_time': video.upload_time.isoformat() if video.upload_time else None,
                    'status': video.status,
                    'metadata': video.metadata
                } for video in videos]
        except Exception as e:
            self.logger.error(f"Error getting user videos: {str(e)}")
            return []
    
    def get_user_tasks(self, user_id: int, status: str = None, 
                      limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """
        获取用户的所有任务
        
        Args:
            user_id: 用户ID
            status: 任务状态
            limit: 限制数量
            offset: 偏移量
            
        Returns:
            任务列表
        """
        try:
            with self.get_session() as db:
                task_dao = TaskDAO(db)
                tasks = task_dao.get_tasks_by_user(user_id, status, limit, offset)
                
                return [{
                    'id': task.id,
                    'task_id': task.task_id,
                    'user_id': task.user_id,
                    'video_id': task.video_id,
                    'task_type': task.task_type,
                    'status': task.status,
                    'progress': task.progress,
                    'priority': task.priority,
                    'created_at': task.created_at.isoformat() if task.created_at else None,
                    'updated_at': task.updated_at.isoformat() if task.updated_at else None,
                    'started_at': task.started_at.isoformat() if task.started_at else None,
                    'completed_at': task.completed_at.isoformat() if task.completed_at else None,
                    'error_message': task.error_message,
                    'parameters': task.parameters
                } for task in tasks]
        except Exception as e:
            self.logger.error(f"Error getting user tasks: {str(e)}")
            return []


# 全局数据库服务实例
db_service = DatabaseService()