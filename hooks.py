#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SRS HTTP Hooks 回调服务器
处理 SRS 的各种事件回调（推流鉴权：param/stream 中需携带 SRS_HOOKS_SECRET）
"""

import os
from flask import Flask, request, jsonify
import json
import logging

app = Flask(__name__)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 推流鉴权密钥（占位符：请通过环境变量 SRS_HOOKS_SECRET 设置，勿使用默认值）
SECRET_KEY = os.environ.get("SRS_HOOKS_SECRET", "YOUR_PUSH_SECRET_PLACEHOLDER")

@app.route('/api/v1/streams', methods=['POST'])
def on_publish():
    """
    处理 on_publish 和 on_unpublish 回调
    如果 param 或 stream 包含密码 返回 200，否则返回 403
    """
    try:
        data = request.get_json()
        logger.info(f"Received request: {request.path}, data: {json.dumps(data, ensure_ascii=False)}")
        
        action = data.get('action', '')
        
        # 如果是 on_publish，需要检查 param 或 stream 是否包含密码
        if action == 'on_publish':
            param = data.get('param', '')
            stream = data.get('stream', '')
            ip = data.get('ip', '')
            
            # 检查 param 或 stream 是否包含密码
            if SECRET_KEY in param or SECRET_KEY in stream or ip == '127.0.0.1':
                logger.info(f"on_publish allowed: stream={stream}, param={param}, ip={ip}")
                return jsonify({'code': 0}), 200
            else:
                logger.warning(f"on_publish denied: stream={stream}, param={param}")
                return jsonify({'code': 403, 'message': 'Access denied'}), 403
        
        # on_unpublish 直接允许
        elif action == 'on_unpublish':
            logger.info(f"on_unpublish: stream={data.get('stream', '')}")
            return jsonify({'code': 0}), 200
        
        # 其他情况默认允许
        else:
            return jsonify({'code': 0}), 200
            
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'code': 500, 'message': str(e)}), 500

@app.route('/api/v1/sessions', methods=['POST'])
def on_play_stop():
    """
    处理 on_play 和 on_stop 回调
    直接返回 200
    """
    try:
        data = request.get_json()
        logger.info(f"Received request: {request.path}, action: {data.get('action', '')}, data: {json.dumps(data, ensure_ascii=False)}")
        
        action = data.get('action', '')
        stream = data.get('stream', '')
        
        if action == 'on_play':
            logger.info(f"on_play: stream={stream}")
        elif action == 'on_stop':
            logger.info(f"on_stop: stream={stream}")
        
        return jsonify({'code': 0}), 200
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'code': 500, 'message': str(e)}), 500

@app.route('/api/v1/dvrs', methods=['POST'])
def on_dvr():
    """
    处理 on_dvr 回调
    直接返回 200
    """
    try:
        data = request.get_json()
        logger.info(f"Received request: {request.path}, data: {json.dumps(data, ensure_ascii=False)}")
        
        stream = data.get('stream', '')
        file = data.get('file', '')
        logger.info(f"on_dvr: stream={stream}, file={file}")
        
        return jsonify({'code': 0}), 200
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'code': 500, 'message': str(e)}), 500

@app.route('/api/v1/hls', methods=['POST'])
def on_hls():
    """
    处理 on_hls 回调
    直接返回 200
    """
    try:
        data = request.get_json()
        logger.info(f"Received request: {request.path}, data: {json.dumps(data, ensure_ascii=False)}")
        
        stream = data.get('stream', '')
        file = data.get('file', '')
        logger.info(f"on_hls: stream={stream}, file={file}")
        
        return jsonify({'code': 0}), 200
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'code': 500, 'message': str(e)}), 500

@app.route('/api/v1/hls/<path:path>', methods=['GET'])
def on_hls_notify(path):
    """
    处理 on_hls_notify 回调（GET 请求）
    直接返回 200
    """
    try:
        logger.info(f"Received request: {request.path}, path={path}")
        logger.info(f"on_hls_notify: path={path}")
        
        return jsonify({'code': 0}), 200
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'code': 500, 'message': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({'status': 'ok'}), 200

@app.route('/', methods=['GET'])
def index():
    """根路径"""
    return jsonify({
        'service': 'SRS HTTP Hooks Server',
        'version': '1.0.0',
        'endpoints': [
            'POST /api/v1/streams - on_publish/on_unpublish',
            'POST /api/v1/sessions - on_play/on_stop',
            'POST /api/v1/dvrs - on_dvr',
            'POST /api/v1/hls - on_hls',
            'GET /api/v1/hls/<path> - on_hls_notify',
            'GET /health - health check'
        ]
    }), 200

if __name__ == '__main__':
    # 监听所有接口，端口 8085
    app.run(host='0.0.0.0', port=8085, debug=False)
