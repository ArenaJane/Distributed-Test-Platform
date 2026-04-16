from queue import Queue

task_queue = Queue(maxsize=100)

def put_queue(task_id):
    if task_queue.full():
        return False

    task_queue.put(task_id)
    return True

def get_queue():
    return task_queue.get()