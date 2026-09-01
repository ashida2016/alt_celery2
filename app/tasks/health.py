# -*- coding: utf-8 -*-
"""健康检查与心跳任务。

Attributes:
    health_check: 一次性健康检查任务，随机延时 5-10 秒后返回诊断 JSON。
    heartbeat: 轻量级定时心跳任务，由 Beat 按 ``HEARTBEAT_INTERVAL`` 间隔调度。
"""

import random
import time
from datetime import datetime, timezone

from app.celery_app import celery_app


@celery_app.task(bind=True, name="app.tasks.health.health_check")
def health_check(self) -> dict:
    """执行一次健康检查。

    模拟一个耗时操作（随机 5-10 秒），返回包含时间戳和状态的诊断信息。

    Returns:
        dict: 健康检查结果，包含以下字段：
            - task_id (str): Celery 任务 ID。
            - invoked_at (str): 任务被调用时的 ISO 8601 时间戳。
            - completed_at (str): 任务完成时的 ISO 8601 时间戳。
            - elapsed_seconds (float): 任务耗时（秒），保留两位小数。
            - status (str): 固定为 ``"ok"``。
    """
    invoked_at = datetime.now(tz=timezone.utc)

    # 模拟耗时操作：随机延时 5-10 秒。
    delay = random.uniform(5, 10)
    time.sleep(delay)

    completed_at = datetime.now(tz=timezone.utc)
    elapsed = (completed_at - invoked_at).total_seconds()

    return {
        "task_id": self.request.id,
        "invoked_at": invoked_at.isoformat(),
        "completed_at": completed_at.isoformat(),
        "elapsed_seconds": round(elapsed, 2),
        "status": "ok",
    }


@celery_app.task(bind=True, name="app.tasks.health.heartbeat")
def heartbeat(self) -> dict:
    """轻量级心跳检查。

    由 Beat 定时调度，仅记录当前时间戳和 worker 信息，不执行耗时操作。
    可用于监控 worker 存活状态。

    Returns:
        dict: 心跳结果，包含以下字段：
            - task_id (str): Celery 任务 ID。
            - timestamp (str): 心跳时刻的 ISO 8601 时间戳。
            - worker (str): 执行该任务的 worker 主机名。
            - status (str): 固定为 ``"alive"``。
    """
    now = datetime.now(tz=timezone.utc)

    return {
        "task_id": self.request.id,
        "timestamp": now.isoformat(),
        "worker": self.request.hostname or "unknown",
        "status": "alive",
    }
