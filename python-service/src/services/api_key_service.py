"""
API密钥管理服务
集成数据库服务和API池管理器
"""
from typing import List, Dict, Optional, Any
from datetime import datetime
import logging

# 导入现有的API池管理器
from ..core.api_pool_manager import api_pool_manager, ModelType, APIKeyInfo
# 导入数据库服务
from ..services.database_service import db_service


class APIKeyService:
    """
    API密钥管理服务，协调API池管理器和数据库操作
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.db_service = db_service
        self.pool_manager = api_pool_manager
    
    def sync_keys_from_database(self):
        """
        从数据库同步API密钥到内存池
        """
        try:
            # 获取所有模型类型的密钥
            for model_type in ModelType:
                db_keys = self.db_service.get_active_api_keys(model_type.value)
                
                for db_key in db_keys:
                    # 添加到API池中
                    self.pool_manager.add_key(
                        model_type,
                        db_key['api_key_preview'][:-3] + '***',  # 使用脱敏后的密钥（实际上我们会从安全存储获取真实密钥）
                        quota_total=db_key['quota_total']
                    )
            
            self.logger.info("API keys synced from database to pool")
        except Exception as e:
            self.logger.error(f"Error syncing API keys from database: {str(e)}")
    
    def add_api_key(self, model_type: str, api_key: str, quota_total: float = 1000.0, 
                   description: str = None) -> bool:
        """
        添加API密钥到数据库和内存池
        
        Args:
            model_type: 模型类型
            api_key: API密钥
            quota_total: 总额度
            description: 描述
            
        Returns:
            是否添加成功
        """
        try:
            # 添加到数据库
            model_enum = ModelType(model_type)
            from ..database.dao import APIKeyDAO
            with self.db_service.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                api_key_obj = api_key_dao.create_api_key(
                    model_type=model_type,
                    api_key=api_key,
                    quota_total=quota_total,
                    description=description
                )
                db.commit()
                db_key = {
                    'id': api_key_obj.id,
                    'model_type': api_key_obj.model_type,
                    'api_key_preview': api_key_obj.api_key[:10] + '...' if api_key_obj.api_key else '',
                    'quota_total': api_key_obj.quota_total,
                    'quota_used': api_key_obj.quota_used,
                    'quota_remaining': api_key_obj.quota_remaining,
                    'is_active': api_key_obj.is_active,
                    'error_count': api_key_obj.error_count,
                    'last_used': api_key_obj.last_used,
                    'description': api_key_obj.description
                }
            
            if db_key:
                # 添加到API池
                success = self.pool_manager.add_key(
                    model_enum,
                    api_key,
                    quota_total=quota_total
                )
                
                if success:
                    self.logger.info(f"Added API key for {model_type} to both database and pool")
                    return True
                else:
                    self.logger.warning(f"Failed to add API key to pool for {model_type}")
                    return False
            
            return False
        except Exception as e:
            self.logger.error(f"Error adding API key: {str(e)}")
            return False
    
    def get_available_keys(self, model_type: str) -> List[Dict[str, Any]]:
        """
        获取指定模型类型的可用API密钥
        
        Args:
            model_type: 模型类型
            
        Returns:
            可用密钥列表
        """
        try:
            # 从数据库获取活跃密钥
            db_keys = self.db_service.get_active_api_keys(model_type)
            
            # 从内存池获取可用密钥
            pool_keys = self.pool_manager.get_pool_status(ModelType(model_type))
            
            # 合并信息
            available_keys = []
            for db_key in db_keys:
                # 匹配数据库和池中的信息
                available_keys.append({
                    'id': db_key['id'],
                    'model_type': db_key['model_type'],
                    'api_key_preview': db_key['api_key_preview'],
                    'quota_total': db_key['quota_total'],
                    'quota_used': db_key['quota_used'],
                    'quota_remaining': db_key['quota_remaining'],
                    'is_active': db_key['is_active'],
                    'error_count': db_key['error_count'],
                    'last_used': db_key['last_used'],
                    'description': db_key['description'],
                    # 来自池的信息
                    'pool_status': 'active' if db_key['is_active'] and db_key['quota_remaining'] > 0 else 'inactive'
                })
            
            return available_keys
        except Exception as e:
            self.logger.error(f"Error getting available keys: {str(e)}")
            return []
    
    def update_key_usage(self, key_id: int, usage: float, success: bool = True) -> bool:
        """
        更新API密钥使用情况
        
        Args:
            key_id: 密钥ID
            usage: 使用量
            success: 请求是否成功
            
        Returns:
            是否更新成功
        """
        try:
            # 更新数据库
            from ..database.dao import APIKeyDAO
            with self.db_service.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                key_obj = api_key_dao.update_key_quota(key_id, usage, success)
                if key_obj:
                    db.commit()
                    # 这里我们需要一种机制来同步更新池中的额度
                    # 由于APIKeyInfo是通过引用共享的，更新数据库会影响整体状态
                    self.logger.info(f"Updated API key usage for key {key_id}, usage: {usage}, success: {success}")
                    return True
            
            return False
        except Exception as e:
            self.logger.error(f"Error updating key usage: {str(e)}")
            return False
    
    def get_key_for_model(self, model_type: str, strategy: str = "round_robin") -> Optional[APIKeyInfo]:
        """
        为指定模型获取可用的API密钥
        
        Args:
            model_type: 模型类型
            strategy: 选择策略
            
        Returns:
            可用的API密钥信息，如果没有可用密钥则返回None
        """
        try:
            model_enum = ModelType(model_type)
            key_info = self.pool_manager.get_key(model_enum, strategy)
            
            if key_info and self.pool_manager.check_quota(key_info):
                return key_info
            else:
                self.logger.warning(f"No available keys in pool for {model_type}")
                return None
        except Exception as e:
            self.logger.error(f"Error getting key for model {model_type}: {str(e)}")
            return None
    
    def get_pool_status(self, model_type: Optional[str] = None) -> Dict[str, Any]:
        """
        获取API池状态
        
        Args:
            model_type: 模型类型，如果为None则返回所有模型的状态
            
        Returns:
            池状态信息
        """
        try:
            if model_type:
                model_enum = ModelType(model_type)
                return self.pool_manager.get_pool_status(model_enum)
            else:
                return self.pool_manager.get_pool_status()
        except Exception as e:
            self.logger.error(f"Error getting pool status: {str(e)}")
            return {}
    
    def refresh_key_quota(self, key_id: int, new_quota: float) -> bool:
        """
        刷新API密钥额度
        
        Args:
            key_id: 密钥ID
            new_quota: 新额度
            
        Returns:
            是否刷新成功
        """
        try:
            # 更新数据库
            from ..database.dao import APIKeyDAO
            with self.db_service.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                key_obj = api_key_dao.refresh_key_quota(key_id, new_quota)
                if key_obj:
                    db.commit()
                    db_key = {
                        'id': key_obj.id,
                        'model_type': key_obj.model_type,
                        'api_key_preview': key_obj.api_key[:10] + '...' if key_obj.api_key else '',
                        'quota_total': key_obj.quota_total,
                        'quota_used': key_obj.quota_used,
                        'quota_remaining': key_obj.quota_remaining,
                        'is_active': key_obj.is_active,
                        'error_count': key_obj.error_count,
                        'last_used': key_obj.last_used,
                        'description': key_obj.description
                    }
                    
                    # 目前无法直接更新池中的特定密钥额度
                    # 我们需要重新同步
                    self.sync_keys_from_database()
                    self.logger.info(f"Refreshed quota for key {key_id} to {new_quota}")
                    return True
            
            return False
        except Exception as e:
            self.logger.error(f"Error refreshing key quota: {str(e)}")
            return False
    
    def disable_key(self, key_id: int, reason: str = "") -> bool:
        """
        禁用API密钥
        
        Args:
            key_id: 密钥ID
            reason: 禁用原因
            
        Returns:
            是否禁用成功
        """
        try:
            # 更新数据库
            from ..database.dao import APIKeyDAO
            with self.db_service.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                key_obj = api_key_dao.disable_key(key_id, reason)
                if key_obj:
                    db.commit()
                    db_key = {
                        'id': key_obj.id,
                        'model_type': key_obj.model_type,
                        'api_key_preview': key_obj.api_key[:10] + '...' if key_obj.api_key else '',
                        'quota_total': key_obj.quota_total,
                        'quota_used': key_obj.quota_used,
                        'quota_remaining': key_obj.quota_remaining,
                        'is_active': key_obj.is_active,
                        'error_count': key_obj.error_count,
                        'last_used': key_obj.last_used,
                        'description': key_obj.description
                    }
                    
                    # 目前无法直接更新池中的特定密钥状态
                    # 我们需要重新同步
                    self.sync_keys_from_database()
                    self.logger.info(f"Disabled key {key_id} due to: {reason}")
                    return True
            
            return False
        except Exception as e:
            self.logger.error(f"Error disabling key: {str(e)}")
            return False
    
    def enable_key(self, key_id: int) -> bool:
        """
        启用API密钥
        
        Args:
            key_id: 密钥ID
            
        Returns:
            是否启用成功
        """
        try:
            # 更新数据库
            from ..database.dao import APIKeyDAO
            with self.db_service.get_session() as db:
                api_key_dao = APIKeyDAO(db)
                key_obj = api_key_dao.enable_key(key_id)
                if key_obj:
                    db.commit()
                    db_key = {
                        'id': key_obj.id,
                        'model_type': key_obj.model_type,
                        'api_key_preview': key_obj.api_key[:10] + '...' if key_obj.api_key else '',
                        'quota_total': key_obj.quota_total,
                        'quota_used': key_obj.quota_used,
                        'quota_remaining': key_obj.quota_remaining,
                        'is_active': key_obj.is_active,
                        'error_count': key_obj.error_count,
                        'last_used': key_obj.last_used,
                        'description': key_obj.description
                    }
                    
                    # 重新同步
                    self.sync_keys_from_database()
                    self.logger.info(f"Enabled key {key_id}")
                    return True
            
            return False
        except Exception as e:
            self.logger.error(f"Error enabling key: {str(e)}")
            return False


# 全局API密钥服务实例
api_key_service = APIKeyService()