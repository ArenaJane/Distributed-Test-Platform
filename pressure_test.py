import requests
import threading
import time

'''我对系统进行了分阶段并发压测，在低并发（10~50）时系统成功率100%，说明接口层无瓶颈。

在高并发（100）时，成功率下降到19%，主要原因是我在系统中设计了队列限流机制（Queue maxsize），当请求超过系统处理能力时，主动拒绝请求，从而保护系统稳定性。

同时任务执行阶段通过 Semaphore 控制并发为3，因此系统实际处理能力远低于请求QPS，这是一种典型的“削峰填谷”架构设计。

这种设计可以防止系统被突发流量压垮，提高整体稳定性。'''

URL = 'http://127.0.0.1:5000/run'
LOGIN_URL = 'http://127.0.0.1:5000/login'

login_data = {'username': 'admin', 'password': 'j5s9g3'}
login_res = requests.post(url=LOGIN_URL, json=login_data)
if login_res.status_code != 200:
    print(f'响应失败: {login_res.text}')
    exit(1)
TOKEN = login_res.json()['data']['token']
HEADERS = {'Authorization': f'Bearer {TOKEN}'}

success = 0
failed = 0

def send_request():
    global success, failed

    try:
        res = requests.post(url=URL, headers=HEADERS, timeout=5)
        if res.status_code == 200:
            success += 1
        else:
            failed += 1
    except:
        failed += 1

def run_test(concurrency = 10):
    threads = []
    start = time.time()

    for _ in range(concurrency):
        t = threading.Thread(target=send_request)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    end = time.time()

    print(f'总请求数: {concurrency}')
    print(f'成功: {success} , 失败: {failed}')
    print(f'成功率: {success/concurrency:.2f}')
    print(f'耗时: {end-start:.2f}s')
    print(f'QPS: {concurrency/(end-start):.2f}')

if __name__ == '__main__':
    cnt = int(input("请输入并发压测数: "))
    run_test(cnt)