from flask import Blueprint, request, jsonify, send_file
import uuid
import os
from werkzeug.utils import secure_filename
import logging
from src.core.editing_workflow import start_video_editing_task
from src.core.enhanced_editing_workflow import start_enhanced_video_editing_task
from src.services.api_service import api_service
from src.core.enhanced_ai_editor import EnhancedAIEditor

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """主页路由"""
    return jsonify({
        'message': 'Welcome to Auto Video Editor API',
        'version': '0.4.0',
        'features': [
            'Basic video editing',
            'Enhanced video editing with AI analysis',
            'Multi-model AI support',
            'Advanced scene detection',
            'Quality assurance checks',
            'Database persistence',
            'Caching layer',
            'API key management',
            'Advanced analytics',
            'Editing suggestions',
            'Comprehensive content analysis'
        ]
    })

@bp.route('/upload', methods=['POST'])
def upload_video():
    """上传视频文件"""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        file = request.files['video']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # 验证文件类型
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        
        if ext not in ['mp4', 'mov', 'avi', 'mkv', 'wmv', 'flv']:
            return jsonify({'error': f'Unsupported file format: {ext}'}), 400
        
        # 保存文件
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join('uploads', unique_filename)
        file.save(filepath)
        
        # 创建视频记录到数据库
        file_size = os.path.getsize(filepath)
        api_service.create_video_record(
            user_id=1,  # 临时用户ID，实际应用中应从认证信息获取
            filename=unique_filename,
            original_filename=filename,
            file_path=filepath,
            file_size=file_size
        )
        
        return jsonify({
            'message': 'Video uploaded successfully',
            'filename': unique_filename,
            'filepath': filepath
        }), 200
        
    except Exception as e:
        logging.error(f"Upload error: {str(e)}")
        return jsonify({'error': 'Upload failed'}), 500

@bp.route('/edit', methods=['POST'])
def edit_video():
    """启动基础视频编辑任务"""
    try:
        data = request.get_json()
        
        if not data or 'input_file' not in data:
            return jsonify({'error': 'Input file not specified'}), 400
        
        input_file = data['input_file']
        edit_options = data.get('options', {})
        user_preferences = data.get('preferences', {})
        
        # 准备任务参数
        task_params = {
            'input_file': input_file,
            'options': edit_options,
            'preferences': user_preferences
        }
        
        # 创建任务记录
        task_id = api_service.create_task(
            user_id=1,  # 临时用户ID，实际应用中应从认证信息获取
            video_id=1,  # 临时视频ID，实际应用中应从数据库获取
            task_type='basic_edit',
            parameters=task_params,
            priority=1
        )
        
        if not task_id:
            return jsonify({'error': 'Failed to create task'}), 500
        
        # 启动视频编辑任务
        start_video_editing_task(task_params)
        
        return jsonify({
            'message': 'Basic edit task started',
            'task_id': task_id,
            'status': 'processing',
            'type': 'basic'
        }), 200
        
    except Exception as e:
        logging.error(f"Edit error: {str(e)}")
        return jsonify({'error': 'Edit failed'}), 500

@bp.route('/edit-enhanced', methods=['POST'])
def edit_video_enhanced():
    """启动增强版视频编辑任务"""
    try:
        data = request.get_json()
        
        if not data or 'input_file' not in data:
            return jsonify({'error': 'Input file not specified'}), 400
        
        input_file = data['input_file']
        edit_options = data.get('options', {})
        user_preferences = data.get('preferences', {})
        visual_models = data.get('visual_models', ['gpt_vision', 'gemini'])  # 多模型支持
        
        # 准备任务参数
        task_params = {
            'input_file': input_file,
            'options': edit_options,
            'preferences': user_preferences,
            'visual_models': visual_models
        }
        
        # 创建任务记录
        task_id = api_service.create_task(
            user_id=1,  # 临时用户ID，实际应用中应从认证信息获取
            video_id=1,  # 临时视频ID，实际应用中应从数据库获取
            task_type='enhanced_edit',
            parameters=task_params,
            priority=2  # 更高优先级
        )
        
        if not task_id:
            return jsonify({'error': 'Failed to create task'}), 500
        
        # 启动增强版视频编辑任务
        start_enhanced_video_editing_task(task_params)
        
        return jsonify({
            'message': 'Enhanced edit task started',
            'task_id': task_id,
            'status': 'processing',
            'type': 'enhanced',
            'models_used': visual_models
        }), 200
        
    except Exception as e:
        logging.error(f"Enhanced edit error: {str(e)}")
        return jsonify({'error': 'Enhanced edit failed'}), 500

@bp.route('/analyze', methods=['POST'])
def analyze_video():
    """分析视频内容并生成编辑建议"""
    try:
        data = request.get_json()
        
        if not data or 'input_file' not in data:
            return jsonify({'error': 'Input file not specified'}), 400
        
        input_file = data['input_file']
        model_preferences = data.get('visual_models', ['gpt_vision', 'gemini', 'qwen'])
        
        # 构建完整文件路径
        filepath = os.path.join('uploads', input_file)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'Input file not found'}), 404
        
        # 使用增强版AI编辑器进行分析
        editor = EnhancedAIEditor()
        analysis_result = editor.analyze_comprehensive_content(filepath, model_preferences)
        
        return jsonify({
            'message': 'Video analysis completed',
            'input_file': input_file,
            'analysis_result': analysis_result,
            'models_used': model_preferences
        }), 200
        
    except Exception as e:
        logging.error(f"Analysis error: {str(e)}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@bp.route('/status/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """获取任务状态"""
    status = api_service.get_task_status(task_id)
    
    if 'error' in status:
        return jsonify(status), 404
    
    return jsonify(status), 200

@bp.route('/download/<filename>', methods=['GET'])
def download_video(filename):
    """下载编辑后的视频"""
    try:
        filepath = os.path.join('outputs', filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(filepath, as_attachment=True)
        
    except Exception as e:
        logging.error(f"Download error: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500

@bp.route('/api-keys', methods=['GET'])
def get_api_keys():
    """获取API密钥状态"""
    try:
        model_type = request.args.get('model_type', 'openai')
        keys = api_service.get_available_api_keys(model_type)
        
        return jsonify({
            'model_type': model_type,
            'keys': keys,
            'total': len(keys),
            'active': len([k for k in keys if k['is_active']])
        }), 200
    except Exception as e:
        logging.error(f"Get API keys error: {str(e)}")
        return jsonify({'error': 'Failed to get API keys'}), 500

@bp.route('/stats', methods=['GET'])
def get_system_stats():
    """获取系统统计信息"""
    try:
        stats = api_service.get_system_stats()
        return jsonify(stats), 200
    except Exception as e:
        logging.error(f"Get system stats error: {str(e)}")
        return jsonify({'error': 'Failed to get system stats'}), 500