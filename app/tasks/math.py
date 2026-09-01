# -*- coding: utf-8 -*-
"""数学运算任务。

提供基础数学运算的 Celery 任务，作为普通任务的使用示例。
"""

from app.celery_app import celery_app


@celery_app.task(name="app.tasks.math.add")
def add(x: int | float, y: int | float) -> int | float:
    """计算两个数的和。

    Args:
        x: 加数。
        y: 被加数。

    Returns:
        两数之和。

    Examples:
        >>> add.delay(3, 5).get(timeout=10)
        8
    """
    return x + y
