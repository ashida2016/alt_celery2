# -*- coding: utf-8 -*-
"""Celery 高级配置模块。

包含序列化策略、时区、任务执行策略以及 Beat 定时任务调度表。

Beat 调度表中的 ``heartbeat`` 任务间隔可通过环境变量
``HEARTBEAT_INTERVAL`` 动态配置（单位：秒，默认 30）。

Environment Variables:
    HEARTBEAT_INTERVAL: 心跳检查间隔秒数，默认 ``30``。
"""

import os

# pyrefly: ignore [missing-import]
from celery.schedules import crontab

# ---------------------------------------------------------------------------
# 序列化与安全
# ---------------------------------------------------------------------------
task_serializer: str = "json"
result_serializer: str = "json"
accept_content: list[str] = ["json"]
result_expires: int = 3600  # 任务结果过期时间（秒）

# ---------------------------------------------------------------------------
# 时区
# ---------------------------------------------------------------------------
timezone: str = "Asia/Shanghai"
enable_utc: bool = True

# ---------------------------------------------------------------------------
# 任务执行策略
# ---------------------------------------------------------------------------
task_acks_late: bool = True  # 任务完成后才确认，防止 worker 崩溃丢失任务
worker_prefetch_multiplier: int = 1  # 配合 acks_late 实现公平调度
task_reject_on_worker_lost: bool = True  # worker 意外退出时拒绝任务，允许重试
task_track_started: bool = True  # 追踪任务 STARTED 状态

# ---------------------------------------------------------------------------
# Beat 定时任务调度表
# ---------------------------------------------------------------------------
_heartbeat_interval: int = int(os.environ.get("HEARTBEAT_INTERVAL", "30"))

beat_schedule: dict = {
    # 定时报告：每分钟执行一次
    "scheduled-report-every-minute": {
        "task": "app.tasks.schedule.scheduled_report",
        "schedule": crontab(minute="*/1"),
        "args": (),
    },
    # 心跳检查：每 N 秒执行一次（N 由环境变量 HEARTBEAT_INTERVAL 定义）
    "heartbeat-every-n-seconds": {
        "task": "app.tasks.health.heartbeat",
        "schedule": _heartbeat_interval,  # 整数秒即可作为 schedule
        "args": (),
    },
}
