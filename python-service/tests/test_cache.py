"""
缓存功能测试
"""
import unittest
import os
import sys
from unittest.mock import patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.cache.cache_manager import CacheManager


class TestCacheManager(unittest.TestCase):
    """缓存管理器测试类"""
    
    def setUp(self):
        """设置测试环境"""
        self.cache_manager = CacheManager(use_redis=False)  # 使用内存缓存进行测试
    
    def test_set_and_get(self):
        """测试设置和获取缓存"""
        key = 'test_key'
        value = {'data': 'test_value'}
        
        # 设置缓存
        self.cache_manager.set(key, value)
        
        # 获取缓存
        retrieved_value = self.cache_manager.get(key)
        
        self.assertEqual(retrieved_value, value)
    
    def test_get_nonexistent_key(self):
        """测试获取不存在的键"""
        key = 'nonexistent_key'
        default_value = 'default'
        
        retrieved_value = self.cache_manager.get(key, default_value)
        
        self.assertEqual(retrieved_value, default_value)
    
    def test_has_key(self):
        """测试键存在性检查"""
        existing_key = 'existing_key'
        nonexistent_key = 'nonexistent_key'
        
        # 设置一个键
        self.cache_manager.set(existing_key, 'value')
        
        # 检查存在的键
        self.assertTrue(self.cache_manager.has_key(existing_key))
        
        # 检查不存在的键
        self.assertFalse(self.cache_manager.has_key(nonexistent_key))
    
    def test_delete(self):
        """测试删除缓存项"""
        key = 'delete_test_key'
        value = 'delete_test_value'
        
        # 设置缓存
        self.cache_manager.set(key, value)
        
        # 验证已设置
        self.assertTrue(self.cache_manager.has_key(key))
        
        # 删除缓存
        self.cache_manager.delete(key)
        
        # 验证已删除
        self.assertFalse(self.cache_manager.has_key(key))
    
    def test_clear(self):
        """测试清空缓存"""
        # 设置多个键
        self.cache_manager.set('key1', 'value1')
        self.cache_manager.set('key2', 'value2')
        self.cache_manager.set('key3', 'value3')
        
        # 验证都存在
        self.assertTrue(self.cache_manager.has_key('key1'))
        self.assertTrue(self.cache_manager.has_key('key2'))
        self.assertTrue(self.cache_manager.has_key('key3'))
        
        # 清空缓存
        self.cache_manager.clear()
        
        # 验证都被清空
        self.assertFalse(self.cache_manager.has_key('key1'))
        self.assertFalse(self.cache_manager.has_key('key2'))
        self.assertFalse(self.cache_manager.has_key('key3'))
    
    def test_expire(self):
        """测试缓存过期（在内存缓存中的模拟）"""
        key = 'expire_test_key'
        value = 'expire_test_value'
        
        # 设置带过期时间的缓存（在内存缓存中，我们模拟立即过期）
        self.cache_manager.set(key, value, expire=0.01)  # 10ms后过期
        
        # 立即获取，应该存在
        self.assertTrue(self.cache_manager.has_key(key))
        
        # 等待过期
        import time
        time.sleep(0.02)  # 等待20ms
        
        # 检查是否已过期
        self.assertFalse(self.cache_manager.has_key(key))


if __name__ == '__main__':
    unittest.main()