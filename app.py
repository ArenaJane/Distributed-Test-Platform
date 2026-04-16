from flask import Flask, request, jsonify, send_from_directory, redirect
import os
import threading
from scheduler.queue_manager import put_queue
from services.task_service import create_task, get_task
from utils.config_loader import config
from services.auth_service import login_test
from services.user_service import get_user
from utils.decorators import login_required
from scheduler.dispatcher import start_workers
from scheduler.monitor import monitor
from services.constants import WAITING

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_DIR = os.path.join(BASE_DIR, config['data']['user_file'])

def create_app():

    app = Flask(__name__,  static_folder=None)

    @app.route('/')
    def index():
        return 'Test Platform Running'

    @app.route('/health')
    def health():
        return {
            'status': 'OK'
        }

    @app.route('/login', methods=['POST'])
    def login():
        data = request.json
        username = data.get('username')
        password = data.get('password')
        user = get_user(username)
        if not user:
            return jsonify({'msg': 'User not found'}), 404
        print(f"用户数据库: {user}")
        print(f"输入的用户名: {username}")
        print(f"输入的密码: {password}")
        print(f"数据库中的密码: {user['password']}")
        token = login_test(username, password, user)
        if token:
            print("密码验证成功")
            return jsonify({
                'code': 0,
                'msg': 'Login Success',
                'data': {
                    'token': token
                }
            })
        print("密码验证失败")
        return jsonify({'msg': 'Login Failed'}), 401

    @app.route('/run', methods=['POST'])
    @login_required
    def run():
        task_id = create_task()
        success = put_queue(task_id)
        if not success:
            return jsonify({'msg': 'System is busy, please try again'}), 429
        return jsonify({
            'task_id': task_id
        })

    @app.route('/result', methods=['GET'])
    @login_required
    def result():
        task_id = request.args.get('task_id')
        task = get_task(task_id)
        if not task:
            return jsonify({'msg': 'Task not found'}), 404
        return task

    @app.route('/report/<task_id>')
    def get_report(task_id):
        report_dir = os.path.join(BASE_DIR, 'allure-report', task_id)
        index_path = os.path.join(report_dir, 'index.html')

        if not os.path.exists(index_path):
            return jsonify({'error': 'Report not found'}), 404

        return redirect(f'/report/{task_id}/index.html')

    @app.route('/report/<task_id>/<path:filename>')
    def get_report_file(task_id, filename):
        """返回 Allure 报告中的静态文件（CSS、JS、图片等）"""
        report_dir = os.path.join(BASE_DIR, 'allure-report', task_id)
        return send_from_directory(report_dir, filename)

    @app.route('/retry/<task_id>', methods=['POST'])
    def retry_task(task_id):
        task = get_task(task_id)

        if not task:
            return jsonify({'msg': 'Task not found'}), 404

        if task['status'] != 'failed':
            return jsonify({'msg': 'Only failed task can retry'}), 400

        if task['retry_count'] >= task['max_retries']:
            return jsonify({'msg': 'Max retries exceeded'}), 400

        task['status'] = WAITING
        task['retry_count'] += 1

        put_queue(task_id)
        return jsonify({'msg': 'Task retried', 'retry_count': task['retry_count']})

    return app

app = create_app()
start_workers(3)
threading.Thread(target=monitor, daemon=True).start()

if __name__ == '__main__':
    app.run(debug=True)