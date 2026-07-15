
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, round, avg, count,
    regexp_replace
)
from pyspark.sql.types import (
    DoubleType, IntegerType, LongType
)
import os

spark = SparkSession.builder \
    .appName("SpotifyTrendsETL") \
    .config("spark.sql.shuffle.partitions", "4") \
    .config("spark.sql.ansi.enabled", "false") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")
print("Spark session started")

# ── 1. EXTRACT ─────────────────────────────────────────────────
df = spark.read.csv(
    "data/raw/tracks_features.csv",
    header=True,
    inferSchema=False
)
print(f"Raw records loaded: {df.count()}")

# ── 2. HANDLE EXPLICIT FIRST (before numeric casts) ────────────
df = df.withColumn(
    "explicit",
    when(col("explicit") == "True", "Yes").otherwise("No")
)

# ── 3. CAST NUMERIC COLUMNS ────────────────────────────────────
# ansi.enabled=false means bad values become NULL instead of error
numeric_double = [
    "danceability", "energy", "valence", "tempo",
    "loudness", "acousticness", "instrumentalness",
    "speechiness", "liveness"
]
numeric_int = ["key", "mode", "track_number", "disc_number", "time_signature"]

for c in numeric_double:
    df = df.withColumn(c, col(c).cast(DoubleType()))

for c in numeric_int:
    df = df.withColumn(c, col(c).cast(DoubleType()).cast(IntegerType()))

df = df.withColumn("year", col("year").cast(DoubleType()).cast(IntegerType()))
df = df.withColumn("duration_ms", col("duration_ms").cast(DoubleType()).cast(LongType()))

# ── 4. CLEAN ───────────────────────────────────────────────────
df_clean = df.dropna(subset=["id", "name", "artists", "year"])

df_clean = df_clean.withColumn(
    "artists_clean",
    regexp_replace(regexp_replace(col("artists"), "[\\[\\]\']", ""), "\"", "")
)

df_clean = df_clean.withColumn(
    "duration_sec", round(col("duration_ms") / 1000, 2)
)

df_clean = df_clean.withColumn(
    "energy_category",
    when(col("energy") >= 0.7, "High")
    .when(col("energy") >= 0.4, "Medium")
    .otherwise("Low")
)

df_clean = df_clean.withColumn(
    "mood",
    when(col("valence") >= 0.6, "Happy")
    .when(col("valence") >= 0.3, "Neutral")
    .otherwise("Sad")
)

df_clean = df_clean.withColumn(
    "decade", (col("year") / 10).cast(IntegerType()) * 10
)

df_clean = df_clean.filter(
    (col("year") >= 1950) & (col("year") <= 2024)
)

print(f"Clean records: {df_clean.count()}")

# ── 5. ANALYTICAL TABLES ───────────────────────────────────────
tracks_table = df_clean.select(
    col("id").alias("track_id"),
    col("name").alias("track_name"),
    col("artists_clean").alias("artist_name"),
    col("album"),
    col("year"),
    col("decade"),
    col("release_date"),
    col("explicit"),
    col("duration_ms"),
    col("duration_sec"),
    col("danceability"),
    col("energy"),
    col("energy_category"),
    col("valence"),
    col("mood"),
    col("tempo"),
    col("loudness"),
    col("acousticness"),
    col("instrumentalness"),
    col("speechiness"),
    col("liveness"),
    col("key"),
    col("mode"),
    col("time_signature")
)

year_trends = df_clean.groupBy("year").agg(
    count("id").alias("total_tracks"),
    round(avg("danceability"), 3).alias("avg_danceability"),
    round(avg("energy"), 3).alias("avg_energy"),
    round(avg("valence"), 3).alias("avg_valence"),
    round(avg("tempo"), 2).alias("avg_tempo"),
    round(avg("duration_sec"), 2).alias("avg_duration_sec"),
    round(avg("loudness"), 3).alias("avg_loudness")
).orderBy("year")

decade_trends = df_clean.groupBy("decade").agg(
    count("id").alias("total_tracks"),
    round(avg("danceability"), 3).alias("avg_danceability"),
    round(avg("energy"), 3).alias("avg_energy"),
    round(avg("valence"), 3).alias("avg_valence"),
    round(avg("tempo"), 2).alias("avg_tempo"),
    round(avg("duration_sec"), 2).alias("avg_duration_sec")
).orderBy("decade")

mood_dist = df_clean.groupBy("mood", "energy_category").agg(
    count("id").alias("track_count"),
    round(avg("valence"), 3).alias("avg_valence"),
    round(avg("energy"), 3).alias("avg_energy")
).orderBy("mood")

explicit_trends = df_clean.groupBy("year", "explicit").agg(
    count("id").alias("track_count")
).orderBy("year")

# ── 6. LOAD ────────────────────────────────────────────────────
os.makedirs("data/processed", exist_ok=True)

tracks_table.write.mode("overwrite").parquet("data/processed/tracks")
year_trends.write.mode("overwrite").parquet("data/processed/year_trends")
decade_trends.write.mode("overwrite").parquet("data/processed/decade_trends")
mood_dist.write.mode("overwrite").parquet("data/processed/mood_distribution")
explicit_trends.write.mode("overwrite").parquet("data/processed/explicit_trends")

print("\nETL Complete. Tables written to data/processed/")
print("\nYear Trends Sample:")
year_trends.show(5)
print("\nDecade Trends:")
decade_trends.show()
print("\nMood Distribution:")
mood_dist.show()

spark.stop()
