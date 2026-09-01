# -*- coding: utf-8 -*-
"""Celery 应用实例与初始化配置。

创建全局 Celery 实例，从环境变量读取 Redis Stack 连接信息，
并通过 autodiscover_tasks 自动发现 ``app.tasks`` 下的所有任务模块。

连接格式：``redis://:<password>@<host>:<port>/<db>``

Environment Variables:
    CELERY_BROKER_URL: Redis Stack 消息代理地址（带密码），
        默认 ``redis://:changeme@localhost:6379/0``。
    CELERY_RESULT_BACKEND: Redis Stack 结果后端地址（带密码），
        默认 ``redis://:changeme@localhost:6379/1``。
"""

import os

# pyrefly: ignore [missing-import]
from celery import Celery

# 从环境变量获取 Redis Stack 连接配置，提供合理的本地开发默认值。
# 格式：redis://:<password>@<host>:<port>/<db>
broker_url: str = os.environ.get(
    "CELERY_BROKER_URL",
    "redis://:changeme@localhost:6379/0",
)
result_backend: str = os.environ.get(
    "CELERY_RESULT_BACKEND",
    "redis://:changeme@localhost:6379/1",
)

# 创建 Celery 实例。
celery_app = Celery(
    "alt_celery2",
    broker=broker_url,
    backend=result_backend,
)

# 从独立配置模块加载高级设置（序列化、时区、Beat 调度等）。
celery_app.config_from_object("app.celeryconfig")

# 自动发现 app.tasks 包内的所有任务模块。
# autodiscover_tasks 会为列表中的每个包导入其 tasks 子模块/子包。
celery_app.autodiscover_tasks(["app"])
