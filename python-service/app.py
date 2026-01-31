from flask import Flask, request, jsonify
from config import Config
import os
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 初始化配置
    Config.init_app(app)
    
    # 设置日志
    if Config.LOG_TO_FILE:
        # 配置文件日志
        file_handler = logging.FileHandler(Config.LOG_FILE_PATH)
        file_handler.setLevel(getattr(logging, app.config['LOG_LEVEL']))
        formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s')
        file_handler.setFormatter(formatter)
        app.logger.addHandler(file_handler)
    
    logging.basicConfig(level=getattr(logging, app.config['LOG_LEVEL']))
    
    # 确保必要的目录存在
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    os.makedirs('temp', exist_ok=True)
    
    # 初始化数据库
    try:
        from src.database.database import init_database
        init_database()
        app.logger.info("Database initialized successfully")
    except Exception as e:
        app.logger.error(f"Failed to initialize database: {str(e)}")
    
    # 初始化缓存
    try:
        from src.cache.cache_manager import cache_manager
        app.cache = cache_manager
        app.logger.info("Cache manager initialized successfully")
    except Exception as e:
        app.logger.error(f"Failed to initialize cache: {str(e)}")
    
    # 导入并注册蓝图
    from src.api.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    # 健康检查端点
    @app.route('/health')
    def health_check():
        """健康检查端点"""
        try:
            # 检查数据库连接
            from src.database.database import health_check as db_health_check
            db_ok = db_health_check()
            
            # 检查缓存连接
            cache_ok = app.cache.exists('health_check')
            if not cache_ok:
                app.cache.set('health_check', 'ok', ttl=60)
                cache_ok = True
            
            status = {
                'status': 'healthy',
                'database': 'ok' if db_ok else 'unhealthy',
                'cache': 'ok' if cache_ok else 'unhealthy',
                'timestamp': __import__('datetime').datetime.now().isoformat()
            }
            
            return jsonify(status), 200 if db_ok and cache_ok else 503
        except Exception as e:
            app.logger.error(f"Health check failed: {str(e)}")
            return jsonify({'status': 'unhealthy', 'error': str(e)}), 503
    
    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    # 获取端口配置，默认为5001
    port = int(os.getenv('PORT', 5001))
    
    app.run(debug=True, host='0.0.0.0', port=port)