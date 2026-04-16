项目介绍
这是一个基于 Flask + pytest 的自动化测试执行平台，
通过任务队列实现测试任务的异步执行，
支持并发控制与测试报告生成。

技术栈
- Python
- Flask
- pytest
- Allure

核心功能
- 测试任务提交（HTTP接口）
- 任务队列调度（Queue + 多线程）
- 并发控制（Semaphore）
- 测试执行（subprocess + pytest）
- 测试报告（Allure）
- 日志记录

如何运行
1. 安装依赖
pip install -r requirements.txt

2. 启动服务
python app.py

3. 触发测试
访问 /run 接口

4. 查看报告
访问 /report 路径