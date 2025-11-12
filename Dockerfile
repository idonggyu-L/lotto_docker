FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# 의존성 설치
COPY requirements.txt /app/
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# 코드 복사
COPY . /app/

# 포트 노출
EXPOSE 8000

# 시작 커맨드
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
