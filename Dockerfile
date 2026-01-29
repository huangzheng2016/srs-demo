FROM python:3.11-alpine

WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 暴露端口（与 hooks.py 中的端口一致）
EXPOSE 8085

# 运行应用
CMD ["python", "hooks.py"]
