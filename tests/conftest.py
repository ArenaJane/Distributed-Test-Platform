import pytest
import requests

import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent  # __file__ 是 conftest.py，parent.parent 回到 test_platform
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from utils.config_loader import config

BASE_URL = config['base_url']

@pytest.fixture(scope='session')
def token():
    data = {
        'username': 'admin',
        'password': 'j5s9g3'
    }

    res = requests.post(BASE_URL + '/login', json=data)

    return res.json()['data']['token']