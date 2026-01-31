from flask import Flask, request, jsonify
import os
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

@app.route('/')
def index():
    """主页路由"""
    return jsonify({
        'message': 'Welcome to Auto Video Editor API',
        'version': '0.1.0'
    })

@app.route('/health')
def health_check():
    """健康检查端点"""
    return jsonify({'status': 'healthy'})

@app.route('/upload', methods=['POST'])
def upload_video():
    """上传视频文件（模拟）"""
    return jsonify({
        'message': 'Upload endpoint - mock response',
        'status': 'success'
    })

@app.route('/edit', methods=['POST'])
def edit_video():
    """启动视频编辑任务（模拟）"""
    data = request.get_json()
    logger.info(f"Received edit request with data: {data}")
    
    return jsonify({
        'message': 'Edit task started',
        'task_id': 'mock-task-id-123',
        'status': 'processing'
    })

@app.route('/status/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """获取任务状态（模拟）"""
    return jsonify({
        'task_id': task_id,
        'status': 'completed',
        'progress': 100,
        'result': {
            'output_file': f'output_{task_id}.mp4',
            'duration': 120
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)