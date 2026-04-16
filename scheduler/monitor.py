import time
from services.task_service import get_all_tasks, update_task_failed
from utils.logger import get_task_logger

TIMEOUT = 60

def monitor():
    while True:
        tasks = get_all_tasks()
        now = time.time()
        for task_id, task in tasks.items():
            logger = get_task_logger(task_id)
            if task['status'] == 'running':
                if now - task['start_time'] > TIMEOUT:
                    logger.error(f'Task {task_id} timed out')
                    print(f"任务超时: {task_id}")
                    update_task_failed(task_id, {
                        'type': 'SYSTEM_ERROR',
                        'error': 'TIMEOUT'
                    })

        time.sleep(5)