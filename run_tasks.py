# -*- coding: utf-8 -*-
"""任务调用示例脚本。

独立运行的生产者脚本，演示如何调用所有示例任务并获取结果。
支持在 Docker 容器内或本地（需配置 Redis 连接）运行。

Usage:
    # 在 worker 容器内运行
    docker compose exec worker python run_tasks.py

    # 本地运行（需设置环境变量）
    export CELERY_BROKER_URL=redis://:your_password@your-redis-host:6379/0
    export CELERY_RESULT_BACKEND=redis://:your_password@your-redis-host:6379/1
    python run_tasks.py
"""

import json
import sys
import time

# pyrefly: ignore [missing-import]
from celery.result import AsyncResult

from app.celery_app import celery_app
from app.tasks.health import health_check, heartbeat
from app.tasks.math import add
from app.tasks.schedule import scheduled_report


def _print_section(title: str) -> None:
    """打印分隔标题行。

    Args:
        title: 章节标题文本。
    """
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}")


def _print_result(task_name: str, result: dict | int | float) -> None:
    """格式化打印任务结果。

    Args:
        task_name: 任务名称。
        result: 任务返回值。
    """
    print(f"\n[✓] {task_name} 完成:")
    if isinstance(result, dict):
        print(json.dumps(result, indent=4, ensure_ascii=False))
    else:
        print(f"    结果: {result}")


def run_health_check() -> None:
    """调用 health_check 任务（耗时 5-10 秒）。"""
    _print_section("1. 健康检查 (health_check)")
    print("  发送任务... (预计耗时 5-10 秒)")

    result = health_check.delay()
    print(f"  任务 ID: {result.id}")

    # 阻塞等待结果。
    output = result.get(timeout=30)
    _print_result("health_check", output)


def run_add() -> None:
    """调用 add 加法任务。"""
    _print_section("2. 加法任务 (add)")

    test_cases = [(3, 5), (100, 200), (-7, 7), (3.14, 2.86)]

    for x, y in test_cases:
        result = add.delay(x, y)
        output = result.get(timeout=10)
        print(f"  add({x}, {y}) = {output}  [任务 ID: {result.id}]")


def run_heartbeat() -> None:
    """手动调用一次 heartbeat 心跳任务。"""
    _print_section("3. 心跳检查 (heartbeat)")
    print("  手动触发一次心跳...")

    result = heartbeat.delay()
    output = result.get(timeout=10)
    _print_result("heartbeat", output)


def run_scheduled_report() -> None:
    """手动调用一次 scheduled_report 定时报告任务。"""
    _print_section("4. 定时报告 (scheduled_report)")
    print("  手动触发一次定时报告...")

    result = scheduled_report.delay()
    output = result.get(timeout=10)
    _print_result("scheduled_report", output)


def query_recent_scheduled_results() -> None:
    """查询最近的定时任务执行结果。

    通过 Celery inspect 接口获取活跃和已保留的任务信息，
    并尝试从 Result Backend 获取最近的定时任务结果。
    """
    _print_section("5. 查询定时任务状态")

    # 查询当前活跃任务。
    inspector = celery_app.control.inspect()

    print("\n--- 当前活跃任务 ---")
    active = inspector.active()
    if active:
        for worker_name, tasks in active.items():
            print(f"\n  Worker: {worker_name}")
            if tasks:
                for task in tasks:
                    print(f"    - {task['name']} (ID: {task['id']})")
            else:
                print("    (无活跃任务)")
    else:
        print("  无法连接到 worker 或无活跃任务。")

    # 查询已调度（等待中）的任务。
    print("\n--- 已调度的定时任务 ---")
    scheduled = inspector.scheduled()
    if scheduled:
        for worker_name, tasks in scheduled.items():
            print(f"\n  Worker: {worker_name}")
            if tasks:
                for task in tasks:
                    req = task.get("request", {})
                    print(f"    - {req.get('name', 'unknown')} (ETA: {task.get('eta', 'N/A')})")
            else:
                print("    (无已调度任务)")
    else:
        print("  无已调度的任务。")

    # 查询已注册的任务列表。
    print("\n--- 已注册的任务 ---")
    registered = inspector.registered()
    if registered:
        for worker_name, tasks in registered.items():
            print(f"\n  Worker: {worker_name}")
            for task_name in sorted(tasks):
                # 只显示应用自定义任务，过滤 celery 内置任务。
                if task_name.startswith("app."):
                    print(f"    - {task_name}")


def main() -> None:
    """主函数：依次执行所有示例任务。"""
    print("=" * 60)
    print("  alt_celery2 — 任务调用示例")
    print("=" * 60)
    print(f"  Broker:  {celery_app.conf.broker_url}")
    print(f"  Backend: {celery_app.conf.result_backend}")

    try:
        # 先检查 worker 是否可达。
        print("\n  正在检查 Worker 连接...")
        ping = celery_app.control.inspect().ping()
        if not ping:
            print("\n  [✗] 无法连接到任何 Worker，请确认服务已启动。")
            sys.exit(1)
        print(f"  [✓] 已连接到 {len(ping)} 个 Worker。")

        # 依次执行所有示例任务。
        run_health_check()
        run_add()
        run_heartbeat()
        run_scheduled_report()
        query_recent_scheduled_results()

        _print_section("全部任务执行完成 ✓")

    except KeyboardInterrupt:
        print("\n\n  已取消执行。")
        sys.exit(130)
    except Exception as exc:
        print(f"\n  [✗] 执行出错: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
