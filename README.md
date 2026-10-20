# Spotify Music Trends Analysis — AWS Data Pipeline.

## Project Overview
End-to-end data engineering pipeline analyzing 1.2M+ Spotify tracks to uncover music consumption trends across decades using AWS cloud services.

## Architecture
```
Kaggle Dataset → S3 (Raw) → PySpark ETL (Local/EMR) → S3 (Processed) → Redshift → QuickSight
                                                                                ↑
                                                                         Airflow DAG
```

## Tech Stack
| Layer | Technology |
|---|---|
| Storage | AWS S3 |
| Processing | PySpark |
| Data Warehouse | AWS Redshift Serverless |
| Visualization | AWS QuickSight |
| Orchestration | Apache Airflow |
| Language | Python 3.12, SQL |


## Dataset
- **Source:** Kaggle — Spotify 1.2M+ Songs
- **Size:** 330MB, 1,204,025 raw records
- **Fields:** Audio features (danceability, energy, valence, tempo), artist, album, year, explicit

## Pipeline Phases
1. **Extract** — Download dataset, ingest to S3
2. **Transform** — PySpark ETL: cleaning, feature engineering, analytical tables
3. **Load** — Redshift Serverless via COPY from S3 Parquet
4. **Analyze** — 10 SQL queries for business insights
5. **Visualize** — QuickSight dashboard with 4 charts
6. **Orchestrate** — Airflow DAG for weekly scheduling

## Key Insights
- Music energy increased 96% from 1950s (0.30) to 2020s (0.59)
- Explicit content grew from <5% in 2000 to 30%+ by 2020
- Sad/Low energy is the largest mood category (269K tracks)
- 2020 was the most productive year with 69,363 tracks
- Danceability has steadily increased every decade since 1960s

## Project Structure
```
spotify-trends-aws/
├── data/
│   ├── raw/                  # Raw Kaggle dataset
│   └── processed/            # Parquet output from PySpark
├── etl/
│   ├── 01_spotify_data_collector.py   # Data extraction
│   ├── 02_pyspark_etl.py              # PySpark transformation
│   └── 03_redshift_load.py            # Redshift loading
├── sql/
│   └── analytics_queries.sql          # 10 business queries
├── airflow/
│   └── dags/
│       └── spotify_pipeline.py        # Airflow DAG
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.12+
- Java 17 (for PySpark)
- AWS account with S3, Redshift, QuickSight access
- AWS CLI configured

### Installation
```bash
git clone https://github.com/chiragpatole/spotify-trends-aws.git
cd spotify-trends-aws
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run Pipeline
```bash
# 1. Download dataset
kaggle datasets download -d rodolfofigueroa/spotify-12m-songs -p data/raw/ --unzip

# 2. Run PySpark ETL
python etl/02_pyspark_etl.py

# 3. Upload to S3
aws s3 cp data/processed/ s3://your-bucket/processed/ --recursive

# 4. Load to Redshift
python etl/03_redshift_load.py
```

## Author
**Chirag Patole**
Data Analyst | Data Engineer
Berlin, Germany
[GitHub](https://github.com/chiragpatole)
