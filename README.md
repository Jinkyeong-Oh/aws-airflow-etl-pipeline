# Weather Data ETL Pipeline

Python과 Apache Airflow를 활용하여 날씨 데이터를 수집·가공·검증하고 PostgreSQL에 적재하는 ETL 파이프라인 프로젝트입니다.

Docker 기반으로 실행 환경을 구성하고 AWS EC2에 배포했으며, 원본 데이터는 AWS S3에 저장하도록 구현했습니다.

## 1. Key Features

- Open-Meteo API를 통한 서울 시간별 날씨 데이터 수집
- Pandas 기반 데이터 변환 및 전처리
- 결측치, 중복, 이상치 등 데이터 품질 검증
- PostgreSQL 데이터 적재
- AWS S3 원본 데이터 저장
- Apache Airflow를 활용한 ETL 작업 스케줄링
- Docker Compose 기반 컨테이너 환경 구성
- AWS EC2 배포 및 실행 검증

## 2. Tech Stack

| Category | Technology |
|---|---|
| Language | Python 3.12 |
| Data Processing | Pandas |
| Workflow Orchestration | Apache Airflow 2.10.5 |
| Database | PostgreSQL 16 |
| DB Connection | SQLAlchemy |
| Container | Docker, Docker Compose |
| Cloud | AWS EC2, S3, IAM |
| AWS SDK | Boto3 |
| API | Open-Meteo API |
| Version Control | Git, GitHub |

## 3. Architecture

```text
              Open-Meteo API
                    |
                    v
               Python ETL
                    |
               1.Extract
              (JSON DATA)
                    |
          +---------+---------+
          |                   |
          v                   v
     2.Transform           AWS S3
          |              (raw data)
          v
      3.Validate
          |
          v
       4.Load
          |
          v
      PostgreSQL


             Apache Airflow
                   |
                   v
            weather_etl_dag
                   |
                   v
            run_weather_etl
                   |
                   v
              Python ETL
```

## 4. Implementation

### Data Pipeline

| 단계 | 주요 구현 내용 |
|---|---|
| Extract | Open-Meteo API 데이터 수집 및 JSON 저장, AWS S3 업로드 |
| Transform | Pandas를 활용한 DataFrame 변환 및 컬럼 정리 |
| Validate | 결측치, 중복 데이터, 필수 컬럼 및 데이터 범위 검증 |
| Load | PostgreSQL 테이블 생성 및 최신 예보 데이터 적재 |

### Airflow Scheduling

| 항목 | 설정 |
|---|---|
| DAG ID | weather_etl_dag |
| Schedule | 매일 오전 9시 |
| Timezone | Asia/Seoul |
| Executor | LocalExecutor |
| Retry | 2회 |
| Retry Delay | 5분 |

하나의 PythonOperator에서 ETL 모듈의 `main()` 함수를 호출하여 전체 ETL 프로세스를 실행합니다.

### AWS Infrastructure

- EC2: Docker 기반 Airflow 및 ETL 실행 환경
- S3: 원본 JSON 데이터 저장
- IAM Role: EC2에서 Boto3를 통한 S3 접근 권한 관리
- Security: Airflow Webserver 외부 직접 접근 제한 및 SSH 터널링 적용

## 5. Project Structure

```text
aws-airflow-etl-pipeline/
│
├── airflow/
│   └── logs/
│   └── plugins/
├── dags/
│   └── weather_etl_dag.py
├── src/
│   └── weather_etl.py
│
├── Dockerfile
├── Dockerfile.airflow
├── compose.yaml
├── compose.ec2.yaml
├── requirements.txt
├── requirements-airflow.txt
├── .gitignore
└── README.md
```

## 6. Execution Results

AWS EC2 환경에서 Airflow DAG를 실행하여 전체 ETL 프로세스가 정상적으로 수행되는 것을 확인했습니다.

**ETL Execution Logs**

```text
S3 업로드 완료!
Extract 완료!
Transform 완료!
데이터 이상 없음!
Load 완료!
전체 ETL 파이프라인 실행 완료!
```

**Validation Results**

| 검증 항목 | 결과 |
|---|---|
| API 데이터 수집 | 성공 |
| JSON 원본 데이터 저장 | 성공 |
| AWS S3 업로드 | 성공 |
| 데이터 변환 및 품질 검증 | 성공 |
| PostgreSQL 적재 | 성공 |
| Airflow DAG 실행 | 성공 |

PostgreSQL `weather_data` 테이블에 총 24건의 데이터가 적재된 것을 확인했습니다.
