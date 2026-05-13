FROM python:3.11-slim

WORKDIR /app

# 用阿里云 pip 镜像加速
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "python seed_data/seed.py && uvicorn main:app --host 0.0.0.0 --port 8000"]
