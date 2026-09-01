# -*- coding: utf-8 -*-
"""任务子包。

所有 Celery 任务按功能拆分为独立模块，放置于此目录下。
新增任务时，只需在该目录下创建新的 Python 文件并定义任务函数，
以下自动导入机制会确保任务被 Celery 注册。
"""

import importlib
import pkgutil

# 自动导入当前包内的所有模块，触发 @celery_app.task 装饰器注册。
for _loader, _module_name, _is_pkg in pkgutil.walk_packages(__path__):
    importlib.import_module(f"{__name__}.{_module_name}")

