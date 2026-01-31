"""
数据库模型定义
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class User(Base):
    """用户表"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    settings = Column(JSON)  # 存储用户个性化设置


class Video(Base):
    """视频表"""
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)  # 外键关联用户
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # 文件大小（字节）
    duration = Column(Float)  # 视频时长（秒）
    resolution = Column(String(20))  # 分辨率，如 "1920x1080"
    fps = Column(Float)  # 帧率
    format = Column(String(10))  # 格式，如 "mp4"
    upload_time = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default='uploaded')  # uploaded, processing, completed, failed
    video_metadata = Column(JSON)  # 存储视频元数据（避免使用metadata，这是SQLAlchemy保留字）


class Task(Base):
    """任务表"""
    __tablename__ = 'tasks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(100), unique=True, nullable=False)  # UUID形式的任务ID
    user_id = Column(Integer, nullable=False)  # 外键关联用户
    video_id = Column(Integer, nullable=False)  # 外键关联视频
    task_type = Column(String(50), nullable=False)  # basic, enhanced
    status = Column(String(50), default='created')  # created, queued, processing, completed, failed, cancelled
    progress = Column(Integer, default=0)  # 进度百分比
    priority = Column(Integer, default=1)  # 优先级 (1-5)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    started_at = Column(DateTime)  # 任务开始时间
    completed_at = Column(DateTime)  # 任务完成时间
    error_message = Column(Text)  # 错误信息
    result_data = Column(JSON)  # 存储任务结果数据
    parameters = Column(JSON)  # 存储任务参数


class APIKey(Base):
    """API密钥表"""
    __tablename__ = 'api_keys'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    model_type = Column(String(50), nullable=False)  # openai, gemini, qwen, etc.
    api_key = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    quota_total = Column(Float, default=1000.0)  # 总额度
    quota_used = Column(Float, default=0.0)  # 已使用额度
    quota_remaining = Column(Float, default=1000.0)  # 剩余额度
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_used = Column(DateTime)
    error_count = Column(Integer, default=0)  # 错误次数
    max_errors = Column(Integer, default=3)  # 最大错误次数
    description = Column(String(255))  # 密钥描述


class SystemSetting(Base):
    """系统设置表"""
    __tablename__ = 'system_settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False)  # 设置键名
    value = Column(Text)  # 设置值
    description = Column(Text)  # 设置描述
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# 数据库连接配置
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./auto_video_editor.db')

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """创建所有表"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # 调用处需要关闭会话


# 初始化表结构
if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully!")