import requests
import json
import pandas as pd
import boto3
import os
import logging
from sqlalchemy import create_engine
from sqlalchemy import text


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    force=True
)

logger = logging.getLogger(__name__)

# AWS S3 설정
S3_BUCKET = "weather-etl-1206"
AWS_REGION = "ap-southeast-2"

# S3 파일 업로드
def upload_to_s3(local_file_path, s3_key):
    s3_client = boto3.client(
        "s3",
        region_name = AWS_REGION
    )

    s3_client.upload_file(
        local_file_path,
        S3_BUCKET,
        s3_key
    )

    logger.info(f"S3 업로드 완료: s3://{S3_BUCKET}/{s3_key}")

# 1. Extract: API 데이터 수집
def extract():
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 37.5665,
        "longitude": 126.9780,
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation"
        ],
        "timezone": "Asia/Seoul",
        "forecast_days": 1
    }

    response = requests.get(url, params=params)
    response.raise_for_status() # HTTP 오류 시 확인

    data = response.json()

    # Raw 데이터 저장
    with open("data/raw/weather.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    # AWS S3 업로드 여부 확인
    enable_s3_upload = os.getenv("ENABLE_S3_UPLOAD", "false").lower() == "true"

    if enable_s3_upload:
        upload_to_s3(
            "data/raw/weather.json",
            "raw/weather.json"
        )
        logger.info("S3 업로드 완료!")
        
    else:
        logger.info("S3 업로드 생략(ENABLE_S3_UPLOAD=false)!")

    logger.info("Extract 완료!")
    return data

# 2. Transform: 데이터 변환
def transform(data):
    hourly = data["hourly"]

    df = pd.DataFrame({
        "time": hourly["time"],
        "temperature": hourly["temperature_2m"],
        "humidity": hourly["relative_humidity_2m"],
        "precipitation": hourly["precipitation"]
    })

    df["time"] = pd.to_datetime(df["time"])

    logger.info("transform 완료!")
    return df

# 3. 데이터 품질 검증
def validate_data(df):

    # 데이터 없음
    if df.empty:
        raise ValueError("데이터가 존재하지 않습니다.")

    # 필수 컬럼
    required_columns = [
        "time",
        "temperature",
        "humidity",
        "precipitation"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"필수 컬럼이 누락되었습니다: {missing_columns}")

    # 결측값(Missing Value)
    if df.isnull().sum().sum() > 0:
        raise ValueError("결측치가 존재합니다.")

    # 시간 중복(Duplicate)
    if df["time"].duplicated().sum() > 0:
        raise ValueError("중복된 시간이 존재합니다.")

    # 이상치(Outlier)
    if not df["temperature"].between(-90, 60).all():
        raise ValueError("기온이 정상 범위를 벗어났습니다.")
    
    if not df["humidity"].between(0, 100).all():
        raise ValueError("습도가 0~100 범위를 벗어났습니다.")

    if (df["precipitation"] < 0).any():
        raise ValueError("강수량에 음수가 존재합니다.")

    logger.info("데이터 이상 없음!")

# 4. Load: PostgreSQL 적재
def load(df):

    db_driver = os.getenv("POSTGRES_DRIVER", "psycopg")

    engine = create_engine(
        f"postgresql+{db_driver}://"
        f"{os.getenv('POSTGRES_USER')}:"
        f"{os.getenv('POSTGRES_PASSWORD')}@"
        f"{os.getenv('POSTGRES_HOST')}:"
        f"{os.getenv('POSTGRES_PORT')}/"
        f"{os.getenv('POSTGRES_DB')}"
    )

    # 기존 데이터 삭제 후 이번 예보 데이터 적재
    # weather_data 테이블 구조와 기본키는 유지
    with engine.begin() as connection:
        connection.execute(text("""
		CREATE TABLE IF NOT EXISTS weather_data (
			time TIMESTAMP PRIMARY KEY,
			temperature DOUBLE PRECISION,
			humidity INTEGER,
			precipitation DOUBLE PRECISION
		)
	"""))

        connection.execute(text("DELETE FROM weather_data"))

        df.to_sql(
            name="weather_data",
            con=connection,
            if_exists="append",
            index=False
        )

    logger.info("load 완료!")

# 5. 전체 ETL 실행
def main():
    try:
        data = extract()
        df = transform(data)
        validate_data(df)
        load(df)
    
        logger.info("전체 ETL 파이프라인 실행 완료!")

    except Exception as e:
        logger.error(f"ETL 파이프라인 실패: {e}")
        raise


if __name__ == "__main__":
    main()

