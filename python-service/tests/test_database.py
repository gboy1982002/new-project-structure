"""
数据库功能测试
"""
import unittest
import os
import sys
import tempfile
from unittest.mock import patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.database import DatabaseManager
from src.database.models import Video, Task


class TestDatabase(unittest.TestCase):
    """数据库功能测试类"""
    
    def setUp(self):
        """设置测试环境"""
        # 使用临时数据库进行测试
        self.db_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.db_file.close()
        
        self.db_manager = DatabaseManager(f"sqlite:///{self.db_file.name}")
        self.db_manager.init_db()
    
    def tearDown(self):
        """清理测试环境"""
        os.unlink(self.db_file.name)
    
    def test_create_video_record(self):
        """测试创建视频记录"""
        video_data = {
            'user_id': 1,
            'filename': 'test_video.mp4',
            'original_filename': 'original_test.mp4',
            'file_path': '/path/to/test_video.mp4',
            'file_size': 1024000
        }
        
        video = self.db_manager.create_video(**video_data)
        
        self.assertIsNotNone(video.id)
        self.assertEqual(video.filename, video_data['filename'])
        self.assertEqual(video.file_size, video_data['file_size'])
    
    def test_create_task_record(self):
        """测试创建任务记录"""
        task_data = {
            'user_id': 1,
            'video_id': 1,
            'task_type': 'enhanced_edit',
            'parameters': {'test': 'param'},
            'status': 'created',
            'progress': 0
        }
        
        task = self.db_manager.create_task(**task_data)
        
        self.assertIsNotNone(task.id)
        self.assertEqual(task.task_type, task_data['task_type'])
        self.assertEqual(task.status, task_data['status'])
    
    def test_update_task_status(self):
        """测试更新任务状态"""
        # 先创建一个任务
        task_data = {
            'user_id': 1,
            'video_id': 1,
            'task_type': 'enhanced_edit',
            'parameters': {'test': 'param'},
            'status': 'created',
            'progress': 0
        }
        
        task = self.db_manager.create_task(**task_data)
        
        # 更新状态
        updated_task = self.db_manager.update_task_status(task.id, 'processing', 50)
        
        self.assertEqual(updated_task.status, 'processing')
        self.assertEqual(updated_task.progress, 50)
    
    def test_get_video_by_id(self):
        """测试按ID获取视频"""
        # 创建一个视频
        video_data = {
            'user_id': 1,
            'filename': 'test_video.mp4',
            'original_filename': 'original_test.mp4',
            'file_path': '/path/to/test_video.mp4',
            'file_size': 1024000
        }
        
        created_video = self.db_manager.create_video(**video_data)
        
        # 获取视频
        retrieved_video = self.db_manager.get_video_by_id(created_video.id)
        
        self.assertEqual(retrieved_video.id, created_video.id)
        self.assertEqual(retrieved_video.filename, created_video.filename)


if __name__ == '__main__':
    unittest.main()