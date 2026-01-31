import uuid
import threading
import time
from typing import Dict, Callable, Any
from enum import Enum
import logging
import os
from datetime import datetime

# 导入数据库服务
from ..services.database_service import db_service


class TaskStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskManager:
    """
    任务管理器，负责管理视频编辑任务的生命周期
    现在与数据库服务集成以提供持久化存储
    """
    
    def __init__(self):
        self.tasks: Dict[str, Dict] = {}
        self.lock = threading.Lock()
        self.logger = logging.getLogger(__name__)
        self.use_database = True  # 控制是否使用数据库
    
    def create_task(self, task_type: str, params: Dict[str, Any], callback: Callable = None) -> str:
        """
        创建新任务
        
        Args:
            task_type: 任务类型
            params: 任务参数
            callback: 完成后回调函数
            
        Returns:
            任务ID
        """
        task_id = str(uuid.uuid4())
        
        # 如果启用了数据库，则在数据库中创建任务记录
        if self.use_database:
            user_id = params.get('user_id', 1)  # 默认用户ID，实际应用中应从认证信息获取
            video_id = params.get('video_id', 1)  # 默认视频ID，实际应用中应从参数获取
            priority = params.get('priority', 1)
            
            task_record = db_service.create_task_record(
                user_id=user_id,
                video_id=video_id,
                task_type=task_type,
                parameters=params,
                priority=priority
            )
        
        with self.lock:
            self.tasks[task_id] = {
                'id': task_id,
                'type': task_type,
                'params': params,
                'status': TaskStatus.PENDING,
                'created_at': datetime.now(),
                'started_at': None,
                'completed_at': None,
                'progress': 0,
                'result': None,
                'error': None,
                'callback': callback
            }
        
        self.logger.info(f"Created task {task_id} of type {task_type}")
        return task_id
    
    def start_task(self, task_id: str) -> bool:
        """
        开始执行任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否成功开始任务
        """
        with self.lock:
            if task_id not in self.tasks:
                return False
            
            task = self.tasks[task_id]
            if task['status'] != TaskStatus.PENDING:
                return False
            
            task['status'] = TaskStatus.PROCESSING
            task['started_at'] = datetime.now()
            task['progress'] = 0
            
            # 更新数据库中的任务状态
            if self.use_database:
                db_service.update_task_status(task_id, 'processing')
            
            return True
    
    def update_progress(self, task_id: str, progress: int, result_data: Dict = None) -> bool:
        """
        更新任务进度
        
        Args:
            task_id: 任务ID
            progress: 进度百分比 (0-100)
            result_data: 可选的结果数据
            
        Returns:
            是否更新成功
        """
        with self.lock:
            if task_id not in self.tasks:
                return False
            
            task = self.tasks[task_id]
            task['progress'] = max(0, min(100, progress))  # 确保进度在0-100之间
            
            # 如果提供了结果数据，合并到现有结果中
            if result_data:
                if task['result'] is None:
                    task['result'] = {}
                if isinstance(task['result'], dict):
                    task['result'].update(result_data)
                else:
                    task['result'] = result_data
            
            # 更新数据库中的任务进度
            if self.use_database:
                db_service.update_task_progress(task_id, task['progress'], result_data)
            
            return True
    
    def complete_task(self, task_id: str, result: Any = None) -> bool:
        """
        完成任务
        
        Args:
            task_id: 任务ID
            result: 任务结果
            
        Returns:
            是否完成成功
        """
        with self.lock:
            if task_id not in self.tasks:
                return False
            
            task = self.tasks[task_id]
            task['status'] = TaskStatus.COMPLETED
            task['completed_at'] = datetime.now()
            task['result'] = result
            task['progress'] = 100
            
            # 执行回调
            if task['callback']:
                try:
                    task['callback'](task_id, result)
                except Exception as e:
                    self.logger.error(f"Callback execution failed for task {task_id}: {str(e)}")
            
            # 更新数据库中的任务状态
            if self.use_database:
                db_service.update_task_status(task_id, 'completed')
                if result:
                    db_service.update_task_progress(task_id, 100, {'result_data': result})
            
            self.logger.info(f"Task {task_id} completed")
            return True
    
    def fail_task(self, task_id: str, error: str) -> bool:
        """
        标记任务失败
        
        Args:
            task_id: 任务ID
            error: 错误信息
            
        Returns:
            是否标记成功
        """
        with self.lock:
            if task_id not in self.tasks:
                return False
            
            task = self.tasks[task_id]
            task['status'] = TaskStatus.FAILED
            task['completed_at'] = datetime.now()
            task['error'] = error
            task['progress'] = 100
            
            # 更新数据库中的任务状态
            if self.use_database:
                db_service.mark_task_failed(task_id, error)
            
            self.logger.error(f"Task {task_id} failed: {error}")
            return True
    
    def cancel_task(self, task_id: str) -> bool:
        """
        取消任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否取消成功
        """
        with self.lock:
            if task_id not in self.tasks:
                return False
            
            task = self.tasks[task_id]
            task['status'] = TaskStatus.CANCELLED
            task['completed_at'] = datetime.now()
            task['progress'] = 100
            
            # 更新数据库中的任务状态
            if self.use_database:
                db_service.update_task_status(task_id, 'cancelled')
            
            self.logger.info(f"Task {task_id} cancelled")
            return True
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务状态信息
        """
        # 优先从内存获取状态，如果不存在则从数据库获取
        with self.lock:
            if task_id in self.tasks:
                task = self.tasks[task_id]
                return {
                    'id': task['id'],
                    'type': task['type'],
                    'status': task['status'].value,
                    'created_at': task['created_at'].isoformat() if task['created_at'] else None,
                    'started_at': task['started_at'].isoformat() if task['started_at'] else None,
                    'completed_at': task['completed_at'].isoformat() if task['completed_at'] else None,
                    'progress': task['progress'],
                    'result': task['result'],
                    'error': task['error']
                }
            else:
                # 从数据库获取任务状态
                if self.use_database:
                    task_record = db_service.get_task_by_id(task_id)
                    if task_record:
                        return {
                            'id': task_record['id'],
                            'task_id': task_record['task_id'],
                            'type': task_record['task_type'],
                            'status': task_record['status'],
                            'created_at': task_record['created_at'],
                            'started_at': task_record['started_at'],
                            'completed_at': task_record['completed_at'],
                            'progress': task_record['progress'],
                            'result': task_record['result_data'],
                            'error': task_record['error_message']
                        }
        
        return {'error': 'Task not found'}
    
    def cleanup_old_tasks(self, hours: int = 24) -> int:
        """
        清理旧任务
        
        Args:
            hours: 保留多少小时内的任务
            
        Returns:
            删除的任务数量
        """
        cutoff_time = datetime.now()
        cutoff_time.replace(hour=cutoff_time.hour - hours)
        
        with self.lock:
            old_tasks = [
                task_id for task_id, task in self.tasks.items()
                if task['completed_at'] and task['completed_at'] < cutoff_time
            ]
            
            for task_id in old_tasks:
                del self.tasks[task_id]
            
            self.logger.info(f"Cleaned up {len(old_tasks)} old tasks")
            return len(old_tasks)


# 全局任务管理器实例
task_manager = TaskManager()