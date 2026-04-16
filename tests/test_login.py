import os
import pytest
import requests
from utils.file_loader import load_yaml
from utils.config_loader import config

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, config['data']['login_file'])

data_list = load_yaml(DATA_PATH)
BASE_URL = config['base_url']

# @pytest.mark.parametrize('case', data_list)
# def test_login(case):
#     method = case['request']['method']
#     full_url = BASE_URL+case['request']['url']
#     json_data = case['request'].get('json')
#     headers = case['request'].get('headers')
#
#     response = requests.request(method=method, url=full_url, json=json_data, headers=headers)
#
#     res_json = response.json()
#
#     for item in case['validate']:
#         if 'eq' in item:
#             key, expected = item['eq']
#             assert res_json.get(key) == expected

def test_run(token):
    headers = {
        'Authorization': f'Bearer {token}'
    }
    res = requests.post(BASE_URL + '/run', headers=headers)
    print(res.json())
    assert res.status_code == 200
