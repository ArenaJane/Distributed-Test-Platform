import os
from utils.config_loader import config
from utils.file_loader import load_yaml

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER_FILE = os.path.join(BASE_DIR, config['data']['user_file'])

def get_user(username):
    users = load_yaml(USER_FILE)
    return users.get(username)