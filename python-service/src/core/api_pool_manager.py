"""
API池管理器 - 管理多个API密钥的轮询和额度管理
"""
import os
import time
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import threading
import logging


class ModelType(Enum):
    """模型类型枚举"""
    OPENAI = "openai"
    GEMINI = "gemini"
    QWEN = "qwen"
    MINMAX = "minmax"
    KIMI = "kimi"
    ELEVENLABS = "elevenlabs"


@dataclass
class APIKeyInfo:
    """API密钥信息"""
    key: str
    model_type: ModelType
    quota_remaining: float  # 剩余额度
    quota_total: float = 1000.0  # 总额度
    last_used: float = 0.0  # 上次使用时间
    is_active: bool = True  # 是否激活
    error_count: int = 0  # 错误次数
    max_errors: int = 3  # 最大错误次数，超过则禁用
    db_id: Optional[int] = None  # 数据库中的ID


class APIPoolManager:
    """
    API池管理器，负责管理多个API密钥的轮询和额度管理
    现在支持与数据库服务的集成
    """
    
    def __init__(self):
        self.keys: Dict[ModelType, List[APIKeyInfo]] = {
            ModelType.OPENAI: [],
            ModelType.GEMINI: [],
            ModelType.QWEN: [],
            ModelType.MINMAX: [],
            ModelType.KIMI: [],
            ModelType.ELEVENLABS: [],
        }
        self.lock = threading.RLock()
        self.logger = logging.getLogger(__name__)
        self._load_keys_from_env()
    
    def _load_keys_from_env(self):
        """从环境变量加载API密钥"""
        # 加载OpenAI密钥
        openai_keys = os.getenv('OPENAI_API_KEYS', '').split(',')
        for key in openai_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.OPENAI, key)
        
        # 加载Gemini密钥
        gemini_keys = os.getenv('GEMINI_API_KEYS', '').split(',')
        for key in gemini_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.GEMINI, key)
        
        # 加载Qwen密钥
        qwen_keys = os.getenv('QWEN_API_KEYS', '').split(',')
        for key in qwen_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.QWEN, key)
        
        # 加载MinMax密钥
        minmax_keys = os.getenv('MINMAX_API_KEYS', '').split(',')
        for key in minmax_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.MINMAX, key)
        
        # 加载Kimi密钥
        kimi_keys = os.getenv('KIMI_API_KEYS', '').split(',')
        for key in kimi_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.KIMI, key)
        
        # 加载ElevenLabs密钥
        elevenlabs_keys = os.getenv('ELEVENLABS_API_KEYS', '').split(',')
        for key in elevenlabs_keys:
            key = key.strip()
            if key:
                self.add_key(ModelType.ELEVENLABS, key)
        
        # 如果环境变量中没有密钥，尝试加载单个密钥
        single_keys = [
            (ModelType.OPENAI, os.getenv('OPENAI_API_KEY')),
            (ModelType.GEMINI, os.getenv('GEMINI_API_KEY')),
            (ModelType.QWEN, os.getenv('DASHSCOPE_API_KEY')),
            (ModelType.MINMAX, os.getenv('MINMAX_API_KEY')),
            (ModelType.KIMI, os.getenv('KIMI_API_KEY')),
            (ModelType.ELEVENLABS, os.getenv('ELEVENLABS_API_KEY')),
        ]
        
        for model_type, key in single_keys:
            if key:
                self.add_key(model_type, key)
    
    def add_key(self, model_type: ModelType, key: str, quota_total: float = 1000.0, db_id: Optional[int] = None) -> bool:
        """
        添加API密钥到池中
        
        Args:
            model_type: 模型类型
            key: API密钥
            quota_total: 总额度
            db_id: 数据库中的ID（可选）
            
        Returns:
            是否添加成功
        """
        if not key or not model_type:
            return False
        
        with self.lock:
            # 检查是否已存在相同密钥
            for existing_key in self.keys[model_type]:
                if existing_key.key == key:
                    self.logger.warning(f"Key already exists in pool for {model_type.value}")
                    return False
            
            key_info = APIKeyInfo(
                key=key,
                model_type=model_type,
                quota_remaining=quota_total,
                quota_total=quota_total,
                db_id=db_id  # 添加数据库ID
            )
            self.keys[model_type].append(key_info)
            self.logger.info(f"Added new key to pool for {model_type.value}")
            return True
    
    def get_key(self, model_type: ModelType, strategy: str = "round_robin") -> Optional[APIKeyInfo]:
        """
        获取可用的API密钥
        
        Args:
            model_type: 模型类型
            strategy: 选择策略 ("round_robin", "random", "least_used", "highest_quota")
            
        Returns:
            可用的API密钥信息，如果没有可用密钥则返回None
        """
        with self.lock:
            available_keys = [
                key_info for key_info in self.keys[model_type]
                if key_info.is_active and key_info.quota_remaining > 0 and key_info.error_count < key_info.max_errors
            ]
            
            if not available_keys:
                self.logger.warning(f"No available keys for {model_type.value}")
                return None
            
            if strategy == "round_robin":
                # 轮询策略：按顺序选择下一个密钥
                # 找到上次使用的密钥位置，选择下一个
                last_used_key = getattr(self, f"_last_used_{model_type.value}", None)
                if last_used_key:
                    try:
                        idx = available_keys.index(last_used_key)
                        next_idx = (idx + 1) % len(available_keys)
                    except ValueError:
                        next_idx = 0
                else:
                    next_idx = 0
                
                selected_key = available_keys[next_idx]
                setattr(self, f"_last_used_{model_type.value}", selected_key)
                
            elif strategy == "random":
                # 随机选择
                selected_key = random.choice(available_keys)
                
            elif strategy == "least_used":
                # 选择最近最少使用的
                selected_key = min(available_keys, key=lambda x: x.last_used)
                
            elif strategy == "highest_quota":
                # 选择剩余额度最高的
                selected_key = max(available_keys, key=lambda x: x.quota_remaining)
                
            else:
                # 默认使用轮询
                selected_key = available_keys[0]
            
            # 更新使用时间
            selected_key.last_used = time.time()
            return selected_key
    
    def update_quota(self, key_info: APIKeyInfo, usage: float, success: bool = True):
        """
        更新API密钥的额度
        
        Args:
            key_info: API密钥信息
            usage: 使用量
            success: 请求是否成功
        """
        with self.lock:
            if success:
                key_info.quota_remaining -= usage
                key_info.error_count = 0  # 成功后重置错误计数
            else:
                key_info.error_count += 1
                # 如果错误次数过多，暂时禁用密钥
                if key_info.error_count >= key_info.max_errors:
                    key_info.is_active = False
                    self.logger.warning(f"Deactivated key due to too many errors: {key_info.key[:10]}...")
        
        # 如果有关联的数据库ID，同步到数据库
        if key_info.db_id:
            try:
                from ..services.database_service import db_service
                db_service.update_api_key_usage(key_info.db_id, usage, success)
            except ImportError:
                # 如果数据库服务不可用，记录警告但继续执行
                self.logger.warning("Database service not available for quota update")
            except Exception as e:
                self.logger.error(f"Error updating quota in database for key {key_info.db_id}: {str(e)}")
    
    def check_quota(self, key_info: APIKeyInfo) -> bool:
        """
        检查API密钥是否还有额度
        
        Args:
            key_info: API密钥信息
            
        Returns:
            是否还有额度
        """
        with self.lock:
            return key_info.quota_remaining > 0 and key_info.is_active and key_info.error_count < key_info.max_errors
    
    def refresh_quota(self, key_info: APIKeyInfo, new_quota: float):
        """
        刷新API密钥额度
        
        Args:
            key_info: API密钥信息
            new_quota: 新额度
        """
        with self.lock:
            key_info.quota_remaining = new_quota
            key_info.is_active = True  # 重新激活
            key_info.error_count = 0  # 重置错误计数
            self.logger.info(f"Refreshed quota for key: {key_info.key[:10]}...")
    
    def get_pool_status(self, model_type: Optional[ModelType] = None) -> Dict[str, Any]:
        """
        获取API池状态
        
        Args:
            model_type: 模型类型，如果为None则返回所有模型的状态
            
        Returns:
            池状态信息
        """
        with self.lock:
            if model_type:
                keys = self.keys[model_type]
                total_keys = len(keys)
                active_keys = len([k for k in keys if k.is_active])
                total_quota = sum(k.quota_remaining for k in keys)
                return {
                    "model_type": model_type.value,
                    "total_keys": total_keys,
                    "active_keys": active_keys,
                    "inactive_keys": total_keys - active_keys,
                    "total_remaining_quota": total_quota,
                    "keys": [
                        {
                            "key_preview": k.key[:10] + "...",
                            "quota_remaining": k.quota_remaining,
                            "quota_total": k.quota_total,
                            "is_active": k.is_active,
                            "error_count": k.error_count,
                            "last_used": k.last_used
                        }
                        for k in keys
                    ]
                }
            else:
                status = {}
                for mt in ModelType:
                    status[mt.value] = self.get_pool_status(mt)
                return status
    
    def disable_key(self, key_info: APIKeyInfo, reason: str = ""):
        """
        禁用某个API密钥
        
        Args:
            key_info: API密钥信息
            reason: 禁用原因
        """
        with self.lock:
            key_info.is_active = False
            self.logger.warning(f"Disabled key {key_info.key[:10]}... due to: {reason}")
        
        # 如果有关联的数据库ID，同步到数据库
        if key_info.db_id:
            try:
                from ..services.database_service import db_service
                db_service.disable_key(key_info.db_id, reason)
            except ImportError:
                # 如果数据库服务不可用，记录警告但继续执行
                self.logger.warning("Database service not available for key disable")
            except Exception as e:
                self.logger.error(f"Error disabling key in database for key {key_info.db_id}: {str(e)}")
    
    def enable_key(self, key_info: APIKeyInfo):
        """
        启用某个API密钥
        
        Args:
            key_info: API密钥信息
        """
        with self.lock:
            key_info.is_active = True
            key_info.error_count = 0
            self.logger.info(f"Enabled key {key_info.key[:10]}...")
        
        # 如果有关联的数据库ID，同步到数据库
        if key_info.db_id:
            try:
                from ..services.database_service import db_service
                db_service.enable_key(key_info.db_id)
            except ImportError:
                # 如果数据库服务不可用，记录警告但继续执行
                self.logger.warning("Database service not available for key enable")
            except Exception as e:
                self.logger.error(f"Error enabling key in database for key {key_info.db_id}: {str(e)}")


# 全局API池管理器实例
api_pool_manager = APIPoolManager()