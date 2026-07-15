
import redshift_connector

conn = redshift_connector.connect(
    host="spotify-trends-wg.119044827757.us-east-1.redshift-serverless.amazonaws.com",
    port=5439,
    database="dev",
    user="admin",
    password="Omsairam2015"
)
conn.autocommit = True
cursor = conn.cursor()
print("Connected to Redshift")

IAM_ROLE = "arn:aws:iam::119044827757:role/service-role/AmazonRedshift-CommandsAccessRole-20260715T163303"
S3_BUCKET = "s3://spotify-trends-chirag-use1/processed"

statements = [
    "DROP TABLE IF EXISTS spotify.year_trends",
    """CREATE TABLE spotify.year_trends (
        year             INT,
        total_tracks     BIGINT,
        avg_danceability FLOAT,
        avg_energy       FLOAT,
        avg_valence      FLOAT,
        avg_tempo        FLOAT,
        avg_duration_sec FLOAT,
        avg_loudness     FLOAT
    )""",
    "DROP TABLE IF EXISTS spotify.decade_trends",
    """CREATE TABLE spotify.decade_trends (
        decade           INT,
        total_tracks     BIGINT,
        avg_danceability FLOAT,
        avg_energy       FLOAT,
        avg_valence      FLOAT,
        avg_tempo        FLOAT,
        avg_duration_sec FLOAT
    )""",
    "DROP TABLE IF EXISTS spotify.mood_distribution",
    """CREATE TABLE spotify.mood_distribution (
        mood             VARCHAR(10),
        energy_category  VARCHAR(10),
        track_count      BIGINT,
        avg_valence      FLOAT,
        avg_energy       FLOAT
    )""",
    "DROP TABLE IF EXISTS spotify.explicit_trends",
    """CREATE TABLE spotify.explicit_trends (
        year        INT,
        explicit    VARCHAR(5),
        track_count BIGINT
    )"""
]

for stmt in statements:
    cursor.execute(stmt)
print("Tables recreated")

tables = [
    ("spotify.year_trends",       f"{S3_BUCKET}/year_trends/"),
    ("spotify.decade_trends",     f"{S3_BUCKET}/decade_trends/"),
    ("spotify.mood_distribution", f"{S3_BUCKET}/mood_distribution/"),
    ("spotify.explicit_trends",   f"{S3_BUCKET}/explicit_trends/"),
]

for table, s3_path in tables:
    print(f"Loading {table}...")
    cursor.execute(f"""
        COPY {table}
        FROM '{s3_path}'
        IAM_ROLE '{IAM_ROLE}'
        FORMAT AS PARQUET
    """)
    print(f"  Done")

print("\nRow counts:")
all_tables = ["spotify.tracks"] + [t[0] for t in tables]
for table in all_tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"  {table}: {count:,} rows")

cursor.close()
conn.close()
print("\nRedshift loading complete!")
