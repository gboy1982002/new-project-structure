"""
数据库连接和会话管理
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
import os
from typing import Generator
import logging

# 获取数据库URL配置
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./auto_video_editor.db')

# 创建引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    pool_pre_ping=True,  # 连接池健康检查
    pool_recycle=300,    # 连接回收时间
    echo=os.getenv('DB_ECHO', 'False').lower() == 'true'  # SQL日志
)

# 创建会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

logger = logging.getLogger(__name__)


def get_db_session() -> Generator:
    """
    获取数据库会话的依赖项
    用于FastAPI等框架的依赖注入
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db():
    """
    上下文管理器形式的数据库连接
    用于普通函数调用
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database error: {str(e)}")
        raise
    finally:
        db.close()


def init_database(create_tables: bool = True):
    """
    初始化数据库
    """
    try:
        if create_tables:
            # 导入所有模型以确保表被创建
            from .models import Base
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables created successfully")
        
        # 测试连接
        from sqlalchemy import text
        with get_db() as db:
            db.execute(text("SELECT 1"))
        
        logger.info("Database connection established successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        return False


def get_engine():
    """
    获取数据库引擎
    """
    return engine


# 数据库健康检查
def health_check() -> bool:
    """
    检查数据库连接健康状态
    """
    try:
        from sqlalchemy import text
        with get_db() as db:
            result = db.execute(text("SELECT 1")).fetchone()
            return result is not None
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return False


if __name__ == "__main__":
    # 初始化数据库
    success = init_database()
    if success:
        print("Database initialized successfully!")
    else:
        print("Database initialization failed!")