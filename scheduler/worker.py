import threading
from threading import Semaphore
from scheduler.queue_manager import get_queue
from services.test_service import run_test_async
from utils.logger import get_task_logger

semaphore = Semaphore(3)

def worker():
    while True:
        task_id = get_queue()
        semaphore.acquire()
        try:
            run_test_async(task_id)
        finally:
            semaphore.release()