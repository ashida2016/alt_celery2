# -*- coding: utf-8 -*-
"""定时调度任务。

包含由 Celery Beat 定时触发的任务示例。
"""

from datetime import datetime, timezone

from app.celery_app import celery_app


@celery_app.task(bind=True, name="app.tasks.schedule.scheduled_report")
def scheduled_report(self) -> dict:
    """生成一份定时报告。

    由 Beat 每分钟调度一次，记录执行时间和 worker 信息。
    可作为定时任务的模板，替换为实际业务逻辑（如数据汇总、邮件发送等）。

    Returns:
        dict: 报告内容，包含以下字段：
            - task_id (str): Celery 任务 ID。
            - report_time (str): 报告生成时刻的 ISO 8601 时间戳。
            - worker (str): 执行该任务的 worker 主机名。
            - message (str): 报告摘要信息。
    """
    now = datetime.now(tz=timezone.utc)

    return {
        "task_id": self.request.id,
        "report_time": now.isoformat(),
        "worker": self.request.hostname or "unknown",
        "message": "Scheduled report generated successfully.",
    }
