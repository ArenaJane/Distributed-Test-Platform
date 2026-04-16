import logging
import os

def get_task_logger(task_id):
    dir_name = 'logs'
    os.makedirs(dir_name, exist_ok=True)

    logger = logging.getLogger(f'task_{task_id}.log')
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        file_handler = logging.FileHandler(f'{dir_name}/task_{task_id}.log', encoding='utf-8')
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger