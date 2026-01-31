import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 基本配置
    PROJECT_NAME = "Auto Video Editor"
    VERSION = "0.3.0"
    
    # 文件路径配置
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', 'outputs')
    TEMP_FOLDER = os.getenv('TEMP_FOLDER', 'temp')
    
    # AI模型配置
    MODEL_PATH = os.getenv('MODEL_PATH', 'models/')
    DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'gpt-4-turbo')
    
    # 视频处理配置
    MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 1024 * 1024 * 1000))  # 1GB
    SUPPORTED_FORMATS = ['mp4', 'mov', 'avi', 'mkv', 'wmv', 'flv', 'm4v', 'webm']
    
    # API配置
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_API_KEYS = os.getenv('OPENAI_API_KEYS', '')  # 支持多个API密钥
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_API_KEYS = os.getenv('GEMINI_API_KEYS', '')  # 支持多个API密钥
    DASHSCOPE_API_KEY = os.getenv('DASHSCOPE_API_KEY')  # 通义千问
    QWEN_API_KEYS = os.getenv('QWEN_API_KEYS', '')  # 支持多个API密钥
    MINMAX_API_KEY = os.getenv('MINMAX_API_KEY')
    MINMAX_API_KEYS = os.getenv('MINMAX_API_KEYS', '')  # 支持多个API密钥
    KIMI_API_KEY = os.getenv('KIMI_API_KEY')
    KIMI_API_KEYS = os.getenv('KIMI_API_KEYS', '')  # 支持多个API密钥
    ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY')
    ELEVENLABS_API_KEYS = os.getenv('ELEVENLABS_API_KEYS', '')  # 支持多个API密钥
    
    # 视频处理配置
    SCENE_DETECTION_SENSITIVITY = float(os.getenv('SCENE_DETECTION_SENSITIVITY', 0.3))
    HIGHLIGHT_EXTRACTION_METHOD = os.getenv('HIGHLIGHT_EXTRACTION_METHOD', 'multi_criteria')
    VIDEO_STABILIZATION_ENABLED = os.getenv('VIDEO_STABILIZATION_ENABLED', 'true').lower() == 'true'
    
    # 任务队列配置
    MAX_CONCURRENT_TASKS = int(os.getenv('MAX_CONCURRENT_TASKS', 2))
    ENHANCED_EDITING_ENABLED = os.getenv('ENHANCED_EDITING_ENABLED', 'true').lower() == 'true'
    
    # 数据库配置
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./auto_video_editor.db')
    DB_ECHO = os.getenv('DB_ECHO', 'False').lower() == 'true'
    
    # 缓存配置
    USE_REDIS = os.getenv('USE_REDIS', 'false').lower() == 'true'
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    CACHE_DEFAULT_TTL = int(os.getenv('CACHE_DEFAULT_TTL', 3600))  # 1 hour
    
    # 消息队列配置 (未来扩展)
    USE_CELERY = os.getenv('USE_CELERY', 'false').lower() == 'true'
    CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    
    # 监控配置
    ENABLE_METRICS = os.getenv('ENABLE_METRICS', 'false').lower() == 'true'
    METRICS_ENDPOINT = os.getenv('METRICS_ENDPOINT', '/metrics')
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_TO_FILE = os.getenv('LOG_TO_FILE', 'false').lower() == 'true'
    LOG_FILE_PATH = os.getenv('LOG_FILE_PATH', 'logs/app.log')
    
    # 端口配置
    PORT = int(os.getenv('PORT', 5001))
    
    @classmethod
    def init_app(cls, app):
        """初始化应用配置"""
        os.makedirs(cls.UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(cls.OUTPUT_FOLDER, exist_ok=True)
        os.makedirs(cls.TEMP_FOLDER, exist_ok=True)
        
        # 创建日志目录
        if cls.LOG_TO_FILE:
            log_dir = os.path.dirname(cls.LOG_FILE_PATH)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)