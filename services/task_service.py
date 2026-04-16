import uuid
import time
from services.constants import RUNNING, FINISHED, FAILED, WAITING, TEST_FAILED
from utils.logger import get_task_logger
from scheduler.queue_manager import put_queue

TASKS= {}

def create_task():
    task_id = str(uuid.uuid4())
    TASKS[task_id] = {
        'status': RUNNING,
        'result': None,
        'start_time': time.time(),
        'retry_count': 0,
        'max_retries': 2
    }
    return task_id

def update_task_success(task_id, result):
    TASKS[task_id]['result'] = result
    TASKS[task_id]['status'] = FINISHED
    TASKS[task_id]['end_time'] = time.time()
    TASKS[task_id]['duration'] = TASKS[task_id]['end_time'] - TASKS[task_id]['start_time']

def update_task_failed(task_id, error):
    logger = get_task_logger(task_id)
    if error['type'] == 'ASSERT_ERROR':
        TASKS[task_id]['error'] = error
        TASKS[task_id]['status'] = TEST_FAILED
        TASKS[task_id]['end_time'] = time.time()
        TASKS[task_id]['duration'] = TASKS[task_id]['end_time'] - TASKS[task_id]['start_time']
        return

    if TASKS[task_id]['retry_count'] < TASKS[task_id]['max_retries']:
        TASKS[task_id]['retry_count'] += 1
        TASKS[task_id]['status'] = WAITING

        logger.info(f"🔁 任务重试中... 第 {TASKS[task_id]['retry_count']} 次")
        put_queue(task_id)

    else:
        TASKS[task_id]['status'] = FAILED
        TASKS[task_id]['end_time'] = time.time()
        TASKS[task_id]['error'] = error
        logger.error('❌ 超过最大重试次数，任务最终失败')

    logger.info(f"{task_id} retry attempt {TASKS[task_id]['retry_count']} times")

def get_task(task_id):
    return TASKS.get(task_id)

def get_all_tasks():
    return TASKS.copy()