# alt_celery2

基于 Docker 部署的生产级 Celery 异步任务应用。使用 Redis Stack（带密码保护）作为消息代理和结果后端，集成 Flower 监控面板。

## 功能概述

| 功能 | 说明 |
|------|------|
| 异步任务执行 | 通过 Celery Worker 执行生产者发出的普通任务 |
| 定时任务调度 | 通过 Celery Beat 执行 crontab 和间隔调度任务 |
| 健康检查 | `health_check()` 任务：模拟 5-10 秒耗时操作，返回诊断 JSON |
| 心跳检测 | `heartbeat()` 定时任务：每 N 秒（可配置）上报 worker 存活状态 |
| 加法示例 | `add(x, y)` 普通任务示例 |
| 定时报告 | `scheduled_report()` 每分钟生成一次报告 |
| 监控面板 | Flower Web UI，默认端口 5555 |

## 项目结构

```
alt_celery2/
├── app/
│   ├── __init__.py          # 应用包
│   ├── celery_app.py        # Celery 实例与初始化
│   ├── celeryconfig.py      # 配置（序列化、时区、Beat 调度表）
│   └── tasks/               # 任务子包（按功能分模块）
│       ├── __init__.py
│       ├── health.py        # health_check + heartbeat
│       ├── math.py          # add 加法任务
│       └── schedule.py      # scheduled_report 定时报告
├── Dockerfile               # Python 3.13 + 非特权用户 celeuser
├── docker-compose.yml       # Worker / Beat / Flower 编排
├── .env.example             # 环境变量示例
├── pyproject.toml           # 现代 Python 项目元数据
├── requirements.txt         # 传统依赖列表
├── run_tasks.py             # 任务调用示例脚本
├── update.sh                # 更新部署脚本
└── README.md
```

## 前置条件

- Docker >= 24.0 & Docker Compose >= 2.20
- 一个可访问的 Redis Stack 服务器，并已配置密码认证（本项目不包含 Redis 容器）

## 快速部署

### 1. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env`，设置 Redis Stack 连接地址（带密码，指向你的外部 Redis Stack 服务器）：

```env
CELERY_BROKER_URL=redis://:your_redis_password@your-redis-host:6379/0
CELERY_RESULT_BACKEND=redis://:your_redis_password@your-redis-host:6379/1
HEARTBEAT_INTERVAL=30
FLOWER_PORT=5555
```

> **注意**：连接格式为 `redis://:<password>@<host>:<port>/<db>`，冒号前为空表示无用户名（Redis 默认认证只需密码）。

### 2. 构建并启动

```bash
# 构建镜像
docker compose build

# 启动所有服务（后台运行）
docker compose up -d
```

### 3. 查看服务状态

```bash
docker compose ps
docker compose logs -f worker
```

### 4. 访问 Flower 监控面板

浏览器打开：`http://localhost:5555`

## 任务调用示例

### 通过 Python Shell 调用

```bash
# 进入 worker 容器
docker compose exec worker python
```

```python
from app.tasks.health import health_check
from app.tasks.math import add

# 发送健康检查任务（异步）
result = health_check.delay()
print(result.get(timeout=30))
# 输出示例：
# {
#     "task_id": "a1b2c3d4-...",
#     "invoked_at": "2026-09-01T13:00:00+00:00",
#     "completed_at": "2026-09-01T13:00:07.03+00:00",
#     "elapsed_seconds": 7.03,
#     "status": "ok"
# }

# 发送加法任务
result = add.delay(3, 5)
print(result.get(timeout=10))  # 输出：8
```

### 通过 Celery CLI 调用

```bash
# 在 worker 容器内发送任务
docker compose exec worker celery -A app.celery_app call app.tasks.math.add --args='[3, 5]'
```

### 通过 run_tasks.py 一键执行所有示例

```bash
# 在 worker 容器内运行
docker compose exec worker python run_tasks.py
```

该脚本会依次执行：
1. `health_check()` — 健康检查（耗时 5-10 秒）
2. `add(x, y)` — 多组加法运算
3. `heartbeat()` — 手动触发一次心跳
4. `scheduled_report()` — 手动触发一次定时报告
5. 查询当前活跃任务、已调度任务和已注册任务列表

## 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `CELERY_BROKER_URL` | Redis Stack 消息代理地址（带密码） | `redis://:changeme@localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis Stack 结果后端地址（带密码） | `redis://:changeme@localhost:6379/1` |
| `HEARTBEAT_INTERVAL` | 心跳检查间隔（秒） | `30` |
| `FLOWER_PORT` | Flower Web 面板端口 | `5555` |

## Docker 镜像说明

- **基础镜像**：`python:3.13-slim`
- **进程管理**：使用 `tini` 作为 PID 1，正确处理 UNIX 信号
- **安全策略**：所有 Celery 进程以非特权用户 `celeuser`（UID 1000）运行
- **构建优化**：依赖安装层独立缓存，代码变更不触发依赖重装

## 服务架构

```
┌─────────────────────────────────────────────────┐
│           外部 Redis Stack 服务器（密码保护）       │
│              (Broker + Result Backend)          │
└──────────┬──────────┬──────────┬────────────────┘
           │          │          │
    ┌──────▼──┐  ┌────▼───┐  ┌──▼──────┐
    │ Worker  │  │  Beat  │  │ Flower  │
    │ 执行任务 │  │ 调度器  │  │ 监控面板 │
    │ ×4 并发  │  │        │  │ :5555   │
    └─────────┘  └────────┘  └─────────┘
```

## 更新部署

使用 `update.sh` 一键拉取最新代码并重新部署：

```bash
# 标准更新
./update.sh

# 不使用 Docker 构建缓存（依赖变更时使用）
./update.sh --no-cache
```

脚本执行流程：`git pull` → 检查 `.env` → `docker compose down` → `docker compose build` → `docker compose up -d` → 健康检查。未提交的本地更改会自动 stash 暂存。

## 停止与清理

```bash
# 停止所有服务
docker compose down

# 停止并清除数据卷
docker compose down -v
```

## 许可证

MIT License
