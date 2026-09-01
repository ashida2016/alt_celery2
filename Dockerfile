# =============================================================================
# alt_celery2 — 生产级 Celery Worker 镜像
# =============================================================================
# 基于 Python 3.13 slim 镜像，创建专用非特权用户 celeuser 运行 Celery 进程。
# 支持 Worker / Beat / Flower 三种角色，通过 CMD 或 docker-compose 覆盖启动命令。
# =============================================================================

FROM python:3.13-slim AS base

# ---- 系统依赖与用户创建 ----
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        tini \
        curl \
    ; \
    rm -rf /var/lib/apt/lists/*; \
    # 创建专用非特权用户 celeuser（不使用 root 运行 Celery）。
    groupadd --gid 1000 celeuser; \
    useradd --uid 1000 --gid celeuser --create-home --shell /bin/bash celeuser

# ---- 工作目录 ----
WORKDIR /home/celeuser/app

# ---- 安装 Python 依赖 ----
# 先复制依赖清单，利用 Docker 层缓存加速重复构建。
COPY requirements.txt ./
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# ---- 复制应用代码 ----
COPY app/ ./app/
COPY run_tasks.py ./

# ---- 确保文件归属正确 ----
RUN chown -R celeuser:celeuser /home/celeuser/app

# ---- 切换到非特权用户 ----
USER celeuser

# ---- 使用 tini 作为 PID 1，正确处理信号转发 ----
ENTRYPOINT ["tini", "--"]

# ---- 默认启动 Worker（可在 docker-compose 中覆盖） ----
CMD ["celery", "-A", "app.celery_app", "worker", "--loglevel=info"]
