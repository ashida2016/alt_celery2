# -*- coding: utf-8 -*-
"""任务子包。

所有 Celery 任务按功能拆分为独立模块，放置于此目录下。
新增任务时，只需在该目录下创建新的 Python 文件并定义任务函数，
Celery 的 autodiscover 机制会自动加载。
"""
