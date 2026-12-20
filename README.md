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

## 5. Troubleshooting

프로젝트 구현 과정에서 발생한 주요 문제와 해결 내용입니다.

| Issue | Cause | Solution |
|---|---|---|
| Airflow에서 AWS 인증 실패 | EC2 IAM Role이 아닌 로컬 환경에서 실행 | EC2 IAM Role 기반 인증 적용 |
| SQLAlchemy 연결 오류 | Airflow 환경의 SQLAlchemy 버전과 DB Driver 차이 | PostgreSQL Driver 설정 분리 |
| EC2에서 JSON 파일 저장 실패 | Airflow 컨테이너의 파일 쓰기 권한 부족 | 데이터 디렉터리 권한 조정 |
| PostgreSQL 테이블 없음 | EC2 신규 DB에 테이블 미생성 | CREATE TABLE IF NOT EXISTS 적용 |
| Airflow Webserver 메모리 부족 | EC2 메모리 부족으로 Gunicorn 프로세스 종료 | Swap 메모리 구성 |

## 6. Project Structure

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

## 7. Execution Results

AWS EC2 환경에서 Airflow DAG를 실행하여 데이터 수집부터 PostgreSQL 적재까지 전체 ETL 파이프라인의 정상 동작을 확인했습니다.

### 7.1 Airflow DAG

`weather_etl_dag` 등록 및 스케줄링 구성

<img width="1412" height="487" alt="weather_etl_airflow_dag" src="https://github.com/user-attachments/assets/51e5c9ce-0b38-4a8b-bb64-fb828f0ba556" />

### 7.2 ETL Execution Logs

IAM Role 인증, S3 업로드, 데이터 변환 및 검증, PostgreSQL 적재 완료

<img width="1068" height="402" alt="weather_etl_airflow_logs" src="https://github.com/user-attachments/assets/c883f58a-2032-4c40-8af4-1ac9bc873307" />

### 7.3 PostgreSQL Data

최종적으로 PostgreSQL `weather_data` 테이블에 24건의 데이터가 적재된 것을 확인했습니다.

<img width="437" height="387" alt="weather_etl_data" src="https://github.com/user-attachments/assets/0df428bb-22b0-4c23-82b7-d7f9063c55bf" />

