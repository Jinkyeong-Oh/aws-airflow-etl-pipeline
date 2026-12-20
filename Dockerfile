FROM python:3.12-slim

WORKDIR /app

# Python 라이브러리 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Python 소스 코드 복사
COPY src/ ./src/

# ETL 실행
CMD ["python", "src/weather_etl.py"]
