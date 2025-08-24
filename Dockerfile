# Docker配置文件
# 用于在容器环境中运行NetPort Monitor

FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    # Qt6 依赖
    qt6-base-dev \
    libqt6gui6 \
    libqt6widgets6 \
    # 系统工具
    procps \
    net-tools \
    iptables \
    # 清理缓存
    && rm -rf /var/lib/apt/lists/*

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV QT_QPA_PLATFORM=xcb
ENV DISPLAY=:0

# 复制requirements文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 netport && \
    chown -R netport:netport /app

# 切换到非root用户
USER netport

# 暴露端口（如果需要）
# EXPOSE 8080

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import psutil; psutil.net_connections()" || exit 1

# 启动命令
CMD ["python", "main.py"]