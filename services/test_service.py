import subprocess
import threading
import os
import shutil
import sys
from utils.parse_result import parse_result
from utils.logger import get_task_logger
from services.task_service import update_task_success, update_task_failed

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLURE_DIR = os.path.join(PROJECT_ROOT, "allure-results")

TEST_DIR = os.path.join(PROJECT_ROOT, "tests", "local_test")


def run_allure_command(cmd_args):
    """跨平台执行 allure 命令"""
    if sys.platform == 'win32':
        # Windows: 使用 shell
        cmd = ' '.join(f'"{arg}"' if ' ' in arg else arg for arg in cmd_args)
        return subprocess.run(cmd, shell=True, capture_output=True, text=True)
    else:
        # Linux/Mac
        return subprocess.run(cmd_args, capture_output=True, text=True)


def run_test_async(task_id):
    import time
    time.sleep(2)
    REPORT_DIR = os.path.join(PROJECT_ROOT, "allure-report", task_id)
    logger = get_task_logger(task_id)
    try:
        original_cwd = os.getcwd()
        os.chdir(PROJECT_ROOT)
        logger.info(f"🔧 当前工作目录: {os.getcwd()}")

        # 1. 清理目录
        for dir_path in [ALLURE_DIR, REPORT_DIR]:
            if os.path.exists(dir_path):
                logger.info(f"🗑️ 删除: {dir_path}")
                shutil.rmtree(dir_path)

        # 2. 检查测试目录
        if not os.path.exists(TEST_DIR):
            error_msg = f'测试目录不存在: {TEST_DIR}'
            logger.error(f"❌ {error_msg}")
            update_task_failed(task_id, {'error': error_msg})
            os.chdir(original_cwd)
            return

        # 3. 运行 pytest
        logger.info("🚀 执行 pytest...")
        log_path = f'logs/task_{task_id}.log'

        result = subprocess.run(
            ['pytest', TEST_DIR,
             '--maxfail=1', '--disable-warnings', '-q',
             f'--alluredir={ALLURE_DIR}',  # ✅ 绝对路径
             '--clean-alluredir'],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )

        logger.info(f"📄 pytest 退出码: {result.returncode}")

        # 4. 解析结果
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(result.stdout)
        output = result.stdout

        try:
            parsed = parse_result(output)
        except Exception as parse_err:
            logger.error(f"❌ 解析失败: {parse_err}")
            parsed = {'total': 0, 'passed': 0, 'failed': 0, 'pass_rate': 0.0}

        # 5. 生成 Allure 报告
        report_path = None

        if os.path.exists(ALLURE_DIR) and os.listdir(ALLURE_DIR):
            logger.info(f"📁 有 Allure 数据，文件数: {len(os.listdir(ALLURE_DIR))}")

            # 验证 allure 命令
            logger.info("🔍 检查 allure 命令...")
            version_result = run_allure_command(['allure', '--version'])
            if version_result.returncode != 0:
                logger.error(f"❌ allure 命令失败: {version_result.stderr}")
                update_task_failed(task_id, {
                    'error': f'Allure command failed: {version_result.stderr}'
                })
                os.chdir(original_cwd)
                return

            logger.info(f"✅ Allure 版本: {version_result.stdout.strip()}")

            # 生成报告
            logger.info("🚀 生成 Allure 报告...")
            allure_result = run_allure_command([
                'allure', 'generate',
                ALLURE_DIR,  # ✅ 绝对路径
                '-o', REPORT_DIR,  # ✅ 绝对路径
                '--clean'
            ])

            logger.info(f"📄 allure 退出码: {allure_result.returncode}")
            if allure_result.stdout:
                logger.info(f"📄 allure 输出: {allure_result.stdout[:200]}")
            if allure_result.stderr:
                logger.error(f"❌ allure 错误: {allure_result.stderr[:200]}")

            if allure_result.returncode == 0:
                index_path = os.path.join(REPORT_DIR, 'index.html')
                if os.path.exists(index_path):
                    report_path = index_path
                    logger.info(f"✅ 报告生成成功: {report_path}")
                else:
                    logger.warning(f"⚠️ 报告目录存在但缺少 index.html")
            else:
                logger.info(f"❌ 报告生成失败")

        else:
            logger.error(f"⚠️ 无 Allure 数据")

        # 6. 更新任务状态
        if result.returncode == 0:
            update_task_success(task_id, {
                'success': result.returncode,
                **parsed,
                'report_path': f'http://127.0.0.1:5000/report/{task_id}'
            })
        else:
            if parsed.get('failed', 0) > 0:
                update_task_failed(task_id, {
                    'type': 'ASSERT_ERROR',
                    **parsed
                })
            else:
                update_task_failed(task_id, {
                    'type': 'SYSTEM_ERROR',
                    'msg': output
                })

        logger.info(f"✅ 任务完成")
        os.chdir(original_cwd)

    except Exception as e:
        logger.error(f"❌ 异常: {e}")

        if 'original_cwd' in locals():
            os.chdir(original_cwd)

        update_task_failed(task_id, {
            'success': False,
            'output': str(e)
        })