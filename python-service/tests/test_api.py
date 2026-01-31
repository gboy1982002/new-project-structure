"""
API端点测试
"""
import unittest
import tempfile
import os
from unittest.mock import patch, MagicMock
import sys
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.main import bp
from app import app


class TestAPI(unittest.TestCase):
    """API端点测试类"""
    
    def setUp(self):
        """设置测试环境"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # 创建临时上传目录
        os.makedirs('uploads', exist_ok=True)
        os.makedirs('outputs', exist_ok=True)
    
    def test_index_endpoint(self):
        """测试主页端点"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('message', data)
        self.assertIn('version', data)
        self.assertIn('features', data)
    
    def test_health_endpoint(self):
        """测试健康检查端点"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertEqual(data['status'], 'healthy')
    
    @patch('src.services.api_service.api_service.upload_video')
    def test_upload_endpoint(self, mock_upload):
        """测试上传端点"""
        mock_upload.return_value = {
            'message': 'Video uploaded successfully',
            'filename': 'test_video.mp4',
            'filepath': 'uploads/test_video.mp4'
        }
        
        # 创建临时视频文件进行测试
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
            tmp.write(b'test video content')
            tmp_path = tmp.name
        
        try:
            with open(tmp_path, 'rb') as video_file:
                response = self.client.post('/upload', 
                                          data={'video': (video_file, 'test_video.mp4')},
                                          content_type='multipart/form-data')
            
            self.assertEqual(response.status_code, 200)
        finally:
            os.unlink(tmp_path)
    
    def test_invalid_file_upload(self):
        """测试无效文件上传"""
        response = self.client.post('/upload', 
                                  data={'invalid_field': 'not_a_file'},
                                  content_type='multipart/form-data')
        
        self.assertEqual(response.status_code, 400)
    
    def test_stats_endpoint(self):
        """测试统计端点"""
        response = self.client.get('/stats')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('total_videos_processed', data)
        self.assertIn('total_editing_tasks', data)
        self.assertIn('api_usage_stats', data)


if __name__ == '__main__':
    unittest.main()