"""
缓存管理器
提供内存缓存和Redis缓存支持
"""
import json
import pickle
from typing import Any, Optional, Union
from datetime import datetime, timedelta
import hashlib
import threading
import time
import logging

# 尝试导入Redis，如果不成功则使用内存缓存
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    print("Redis not available, using in-memory cache")


class CacheManager:
    """
    缓存管理器，支持内存缓存和Redis缓存
    """
    
    def __init__(self, use_redis: bool = True, redis_host: str = 'localhost', 
                 redis_port: int = 6379, redis_db: int = 0):
        self.logger = logging.getLogger(__name__)
        self.use_redis = use_redis and REDIS_AVAILABLE
        
        if self.use_redis:
            try:
                self.redis_client = redis.Redis(host=redis_host, port=redis_port, db=redis_db, decode_responses=False)
                # 测试Redis连接
                self.redis_client.ping()
                self.logger.info("Connected to Redis successfully")
            except Exception as e:
                self.logger.warning(f"Could not connect to Redis: {str(e)}, falling back to memory cache")
                self.use_redis = False
        
        if not self.use_redis:
            # 使用内存缓存
            self.cache = {}
            self.expire_times = {}
            self.lock = threading.RLock()
        
        self.default_ttl = 3600  # 默认过期时间1小时
    
    def _generate_key(self, key: str) -> str:
        """生成缓存键"""
        return f"auto_video_editor:{key}"
    
    def _is_expired(self, key: str) -> bool:
        """检查键是否已过期（仅适用于内存缓存）"""
        if self.use_redis:
            return False  # Redis会自动处理过期
        
        with self.lock:
            if key in self.expire_times:
                return self.expire_times[key] < datetime.now()
            return False
    
    def _serialize(self, value: Any) -> bytes:
        """序列化值"""
        # 处理特殊对象（如datetime.utcnow函数）
        if callable(value):
            # 如果是函数，转换为字符串标识
            return json.dumps(str(value)).encode('utf-8')
        
        try:
            # 尝试直接JSON序列化
            return json.dumps(value, default=str).encode('utf-8')
        except TypeError:
            # 如果JSON序列化失败，使用pickle
            return pickle.dumps(value)
    
    def _deserialize(self, data: bytes) -> Any:
        """反序列化值"""
        try:
            return json.loads(data.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            # 如果JSON反序列化失败，使用pickle
            return pickle.loads(data)
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            缓存的值，如果不存在或已过期则返回None
        """
        full_key = self._generate_key(key)
        
        if self.use_redis:
            try:
                data = self.redis_client.get(full_key)
                if data:
                    return self._deserialize(data)
                return None
            except Exception as e:
                self.logger.error(f"Error getting from Redis cache: {str(e)}")
                return None
        else:
            with self.lock:
                if key in self.cache and not self._is_expired(key):
                    return self.cache[key]
                else:
                    # 清理过期的键
                    if key in self.cache:
                        del self.cache[key]
                        del self.expire_times[key]
                    return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒），None表示使用默认值
            
        Returns:
            是否设置成功
        """
        full_key = self._generate_key(key)
        ttl = ttl or self.default_ttl
        
        if self.use_redis:
            try:
                serialized_value = self._serialize(value)
                self.redis_client.setex(full_key, ttl, serialized_value)
                return True
            except Exception as e:
                self.logger.error(f"Error setting to Redis cache: {str(e)}")
                return False
        else:
            with self.lock:
                self.cache[key] = value
                self.expire_times[key] = datetime.now() + timedelta(seconds=ttl)
                return True
    
    def delete(self, key: str) -> bool:
        """
        删除缓存值
        
        Args:
            key: 缓存键
            
        Returns:
            是否删除成功
        """
        full_key = self._generate_key(key)
        
        if self.use_redis:
            try:
                result = self.redis_client.delete(full_key)
                return result > 0
            except Exception as e:
                self.logger.error(f"Error deleting from Redis cache: {str(e)}")
                return False
        else:
            with self.lock:
                if key in self.cache:
                    del self.cache[key]
                    del self.expire_times[key]
                    return True
                return False
    
    def exists(self, key: str) -> bool:
        """
        检查缓存键是否存在且未过期
        
        Args:
            key: 缓存键
            
        Returns:
            键是否存在
        """
        full_key = self._generate_key(key)
        
        if self.use_redis:
            try:
                return self.redis_client.exists(full_key) > 0
            except Exception as e:
                self.logger.error(f"Error checking existence in Redis cache: {str(e)}")
                return False
        else:
            with self.lock:
                return key in self.cache and not self._is_expired(key)
    
    def clear(self) -> bool:
        """
        清空所有缓存
        
        Returns:
            是否清空成功
        """
        if self.use_redis:
            try:
                # 删除所有以auto_video_editor:开头的键
                pattern = self._generate_key('*')
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)
                return True
            except Exception as e:
                self.logger.error(f"Error clearing Redis cache: {str(e)}")
                return False
        else:
            with self.lock:
                self.cache.clear()
                self.expire_times.clear()
                return True
    
    def get_many(self, keys: list) -> dict:
        """
        批量获取多个缓存值
        
        Args:
            keys: 缓存键列表
            
        Returns:
            键值对字典
        """
        result = {}
        for key in keys:
            value = self.get(key)
            if value is not None:
                result[key] = value
        return result
    
    def set_many(self, mapping: dict, ttl: Optional[int] = None) -> bool:
        """
        批量设置多个缓存值
        
        Args:
            mapping: 键值对字典
            ttl: 过期时间（秒）
            
        Returns:
            是否设置成功
        """
        success = True
        for key, value in mapping.items():
            if not self.set(key, value, ttl):
                success = False
        return success
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        递增缓存值
        
        Args:
            key: 缓存键
            amount: 递增数量
            
        Returns:
            新值
        """
        full_key = self._generate_key(key)
        
        if self.use_redis:
            try:
                return self.redis_client.incrby(full_key, amount)
            except Exception as e:
                self.logger.error(f"Error incrementing in Redis cache: {str(e)}")
                return None
        else:
            with self.lock:
                current_value = self.cache.get(key, 0)
                if isinstance(current_value, (int, float)):
                    new_value = current_value + amount
                    self.cache[key] = new_value
                    self.expire_times[key] = datetime.now() + timedelta(seconds=self.default_ttl)
                    return new_value
                else:
                    return None
    
    def decrement(self, key: str, amount: int = 1) -> Optional[int]:
        """
        递减缓存值
        
        Args:
            key: 缓存键
            amount: 递减数量
            
        Returns:
            新值
        """
        return self.increment(key, -amount)


# 全局缓存实例
cache_manager = CacheManager()