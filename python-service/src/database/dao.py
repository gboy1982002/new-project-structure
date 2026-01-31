"""
数据访问对象 (DAO) 层
提供对数据库实体的操作接口
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from .models import User, Video, Task, APIKey, SystemSetting


class BaseDAO:
    """基础数据访问对象"""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(self.__class__.__name__)


class UserDAO(BaseDAO):
    """用户数据访问对象"""
    
    def create_user(self, username: str, email: str, settings: Optional[Dict] = None) -> User:
        """创建用户"""
        try:
            user = User(username=username, email=email, settings=settings or {})
            self.db.add(user)
            self.db.flush()  # 获取ID但不提交
            return user
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating user: {str(e)}")
            raise
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        try:
            return self.db.query(User).filter(User.id == user_id).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting user by ID: {str(e)}")
            return None
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        try:
            return self.db.query(User).filter(User.username == username).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting user by username: {str(e)}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        try:
            return self.db.query(User).filter(User.email == email).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting user by email: {str(e)}")
            return None
    
    def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        """更新用户信息"""
        try:
            user = self.get_user_by_id(user_id)
            if user:
                for key, value in kwargs.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                user.updated_at = datetime.utcnow()
                self.db.flush()
            return user
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating user: {str(e)}")
            raise
    
    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        try:
            user = self.get_user_by_id(user_id)
            if user:
                user.is_active = False  # 软删除
                user.updated_at = datetime.utcnow()
                self.db.flush()
                return True
            return False
        except SQLAlchemyError as e:
            self.logger.error(f"Error deleting user: {str(e)}")
            raise


class VideoDAO(BaseDAO):
    """视频数据访问对象"""
    
    def create_video(self, user_id: int, filename: str, original_filename: str, 
                    file_path: str, file_size: int, duration: float = None, 
                    resolution: str = None, fps: float = None, format: str = None,
                    metadata: Optional[Dict] = None) -> Video:
        """创建视频记录"""
        try:
            video = Video(
                user_id=user_id,
                filename=filename,
                original_filename=original_filename,
                file_path=file_path,
                file_size=file_size,
                duration=duration,
                resolution=resolution,
                fps=fps,
                format=format,
                video_metadata=metadata or {}  # 使用正确的字段名
            )
            self.db.add(video)
            self.db.flush()
            return video
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating video: {str(e)}")
            raise
    
    def get_video_by_id(self, video_id: int) -> Optional[Video]:
        """根据ID获取视频"""
        try:
            return self.db.query(Video).filter(Video.id == video_id).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting video by ID: {str(e)}")
            return None
    
    def get_videos_by_user(self, user_id: int, limit: int = 10, offset: int = 0) -> List[Video]:
        """获取用户的视频列表"""
        try:
            return self.db.query(Video).filter(Video.user_id == user_id).offset(offset).limit(limit).all()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting videos by user: {str(e)}")
            return []
    
    def update_video_status(self, video_id: int, status: str) -> Optional[Video]:
        """更新视频状态"""
        try:
            video = self.get_video_by_id(video_id)
            if video:
                video.status = status
                self.db.flush()
            return video
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating video status: {str(e)}")
            raise
    
    def delete_video(self, video_id: int) -> bool:
        """删除视频（软删除）"""
        try:
            video = self.get_video_by_id(video_id)
            if video:
                self.db.delete(video)
                return True
            return False
        except SQLAlchemyError as e:
            self.logger.error(f"Error deleting video: {str(e)}")
            raise


class TaskDAO(BaseDAO):
    """任务数据访问对象"""
    
    def create_task(self, task_id: str, user_id: int, video_id: int, task_type: str, 
                   parameters: Optional[Dict] = None, priority: int = 1) -> Task:
        """创建任务"""
        try:
            task = Task(
                task_id=task_id,
                user_id=user_id,
                video_id=video_id,
                task_type=task_type,
                parameters=parameters or {},
                priority=priority
            )
            self.db.add(task)
            self.db.flush()
            return task
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating task: {str(e)}")
            raise
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """根据ID获取任务"""
        try:
            return self.db.query(Task).filter(Task.task_id == task_id).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting task by ID: {str(e)}")
            return None
    
    def get_task_by_internal_id(self, internal_id: int) -> Optional[Task]:
        """根据内部ID获取任务"""
        try:
            return self.db.query(Task).filter(Task.id == internal_id).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting task by internal ID: {str(e)}")
            return None
    
    def get_tasks_by_user(self, user_id: int, status: str = None, 
                         limit: int = 10, offset: int = 0) -> List[Task]:
        """获取用户任务列表"""
        try:
            query = self.db.query(Task).filter(Task.user_id == user_id)
            if status:
                query = query.filter(Task.status == status)
            return query.order_by(Task.created_at.desc()).offset(offset).limit(limit).all()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting tasks by user: {str(e)}")
            return []
    
    def get_tasks_by_status(self, status: str, limit: int = 10) -> List[Task]:
        """获取指定状态的任务"""
        try:
            return (self.db.query(Task)
                   .filter(Task.status == status)
                   .order_by(Task.priority.desc(), Task.created_at.asc())
                   .limit(limit).all())
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting tasks by status: {str(e)}")
            return []
    
    def update_task_status(self, task_id: str, status: str, progress: int = None) -> Optional[Task]:
        """更新任务状态"""
        try:
            task = self.get_task_by_id(task_id)
            if task:
                task.status = status
                if progress is not None:
                    task.progress = progress
                if status in ['processing', 'started'] and not task.started_at:
                    task.started_at = datetime.utcnow()
                elif status in ['completed', 'failed', 'cancelled']:
                    task.completed_at = datetime.utcnow()
                task.updated_at = datetime.utcnow()
                self.db.flush()
            return task
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating task status: {str(e)}")
            raise
    
    def update_task_progress(self, task_id: str, progress: int, result_data: Optional[Dict] = None) -> Optional[Task]:
        """更新任务进度"""
        try:
            task = self.get_task_by_id(task_id)
            if task:
                task.progress = progress
                task.updated_at = datetime.utcnow()
                if result_data:
                    if task.result_data:
                        task.result_data.update(result_data)
                    else:
                        task.result_data = result_data
                self.db.flush()
            return task
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating task progress: {str(e)}")
            raise
    
    def update_task_result(self, task_id: str, result_data: Dict[str, Any]) -> Optional[Task]:
        """更新任务结果"""
        try:
            task = self.get_task_by_id(task_id)
            if task:
                if task.result_data:
                    task.result_data.update(result_data)
                else:
                    task.result_data = result_data
                task.updated_at = datetime.utcnow()
                self.db.flush()
            return task
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating task result: {str(e)}")
            raise
    
    def mark_task_failed(self, task_id: str, error_message: str) -> Optional[Task]:
        """标记任务失败"""
        try:
            task = self.get_task_by_id(task_id)
            if task:
                task.status = 'failed'
                task.error_message = error_message
                task.completed_at = datetime.utcnow()
                task.updated_at = datetime.utcnow()
                self.db.flush()
            return task
        except SQLAlchemyError as e:
            self.logger.error(f"Error marking task as failed: {str(e)}")
            raise
    
    def delete_task(self, task_id: str) -> bool:
        """删除任务"""
        try:
            task = self.get_task_by_id(task_id)
            if task:
                self.db.delete(task)
                return True
            return False
        except SQLAlchemyError as e:
            self.logger.error(f"Error deleting task: {str(e)}")
            raise


class APIKeyDAO(BaseDAO):
    """API密钥数据访问对象"""
    
    def create_api_key(self, model_type: str, api_key: str, quota_total: float = 1000.0, 
                      description: str = None) -> APIKey:
        """创建API密钥"""
        try:
            api_key_obj = APIKey(
                model_type=model_type,
                api_key=api_key,
                quota_total=quota_total,
                quota_remaining=quota_total,
                description=description
            )
            self.db.add(api_key_obj)
            self.db.flush()
            return api_key_obj
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating API key: {str(e)}")
            raise
    
    def get_api_key_by_id(self, key_id: int) -> Optional[APIKey]:
        """根据ID获取API密钥"""
        try:
            return self.db.query(APIKey).filter(APIKey.id == key_id).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting API key by ID: {str(e)}")
            return None
    
    def get_active_keys_by_model(self, model_type: str) -> List[APIKey]:
        """获取指定模型类型的活跃密钥"""
        try:
            return (self.db.query(APIKey)
                   .filter(APIKey.model_type == model_type,
                          APIKey.is_active == True,
                          APIKey.quota_remaining > 0,
                          APIKey.error_count < APIKey.max_errors)
                   .all())
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting active keys by model: {str(e)}")
            return []
    
    def get_all_keys_by_model(self, model_type: str) -> List[APIKey]:
        """获取指定模型类型的所有密钥"""
        try:
            return self.db.query(APIKey).filter(APIKey.model_type == model_type).all()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting all keys by model: {str(e)}")
            return []
    
    def update_key_quota(self, key_id: int, usage: float, success: bool = True) -> Optional[APIKey]:
        """更新密钥额度"""
        try:
            key = self.get_api_key_by_id(key_id)
            if key:
                if success:
                    key.quota_used += usage
                    key.quota_remaining -= usage
                    key.last_used = datetime.utcnow()
                    key.error_count = 0  # 成功后重置错误计数
                else:
                    key.error_count += 1
                    # 如果错误次数过多，禁用密钥
                    if key.error_count >= key.max_errors:
                        key.is_active = False
                self.db.flush()
            return key
        except SQLAlchemyError as e:
            self.logger.error(f"Error updating key quota: {str(e)}")
            raise
    
    def refresh_key_quota(self, key_id: int, new_quota: float) -> Optional[APIKey]:
        """刷新密钥额度"""
        try:
            key = self.get_api_key_by_id(key_id)
            if key:
                key.quota_total = new_quota
                key.quota_remaining = new_quota
                key.quota_used = 0
                key.is_active = True  # 重新激活
                key.error_count = 0  # 重置错误计数
                self.db.flush()
            return key
        except SQLAlchemyError as e:
            self.logger.error(f"Error refreshing key quota: {str(e)}")
            raise
    
    def disable_key(self, key_id: int, reason: str = "") -> Optional[APIKey]:
        """禁用密钥"""
        try:
            key = self.get_api_key_by_id(key_id)
            if key:
                key.is_active = False
                self.db.flush()
                self.logger.warning(f"Disabled API key {key_id} due to: {reason}")
            return key
        except SQLAlchemyError as e:
            self.logger.error(f"Error disabling key: {str(e)}")
            raise
    
    def enable_key(self, key_id: int) -> Optional[APIKey]:
        """启用密钥"""
        try:
            key = self.get_api_key_by_id(key_id)
            if key:
                key.is_active = True
                key.error_count = 0  # 重置错误计数
                self.db.flush()
            return key
        except SQLAlchemyError as e:
            self.logger.error(f"Error enabling key: {str(e)}")
            raise


class SystemSettingDAO(BaseDAO):
    """系统设置数据访问对象"""
    
    def get_setting(self, key: str) -> Optional[SystemSetting]:
        """获取系统设置"""
        try:
            return self.db.query(SystemSetting).filter(SystemSetting.key == key).first()
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting system setting: {str(e)}")
            return None
    
    def get_setting_value(self, key: str, default: Any = None) -> Any:
        """获取系统设置值"""
        try:
            setting = self.get_setting(key)
            return setting.value if setting else default
        except SQLAlchemyError as e:
            self.logger.error(f"Error getting system setting value: {str(e)}")
            return default
    
    def set_setting(self, key: str, value: str, description: str = None) -> SystemSetting:
        """设置系统设置"""
        try:
            setting = self.get_setting(key)
            if setting:
                setting.value = value
                setting.description = description or setting.description
            else:
                setting = SystemSetting(key=key, value=value, description=description)
                self.db.add(setting)
            setting.updated_at = datetime.utcnow()
            self.db.flush()
            return setting
        except SQLAlchemyError as e:
            self.logger.error(f"Error setting system setting: {str(e)}")
            raise
    
    def delete_setting(self, key: str) -> bool:
        """删除系统设置"""
        try:
            setting = self.get_setting(key)
            if setting:
                self.db.delete(setting)
                return True
            return False
        except SQLAlchemyError as e:
            self.logger.error(f"Error deleting system setting: {str(e)}")
            raise