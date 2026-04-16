import threading
from scheduler.worker import worker

def start_workers(num=3):
    for _ in range(num):
        t = threading.Thread(target=worker, daemon=True)
        t.start()