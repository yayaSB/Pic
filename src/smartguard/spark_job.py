"""Job Spark Structured Streaming optionnel pour la montée en charge.

Le job valide le schéma, calcule des agrégats par fenêtre et écrit une vue
Parquet exploitable par le détecteur. Le chemin local reste la référence de la
démonstration reproductible.
"""

from __future__ import annotations

import argparse


def main() -> None:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import avg, col, from_json, stddev_pop, window
    from pyspark.sql.types import DoubleType, IntegerType, StringType, StructField, StructType

    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", default="localhost:19092")
    parser.add_argument("--topic", default="factory.telemetry")
    parser.add_argument("--checkpoint", default="data/checkpoints/features")
    parser.add_argument("--output", default="data/lake/features")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("smartguard-features").getOrCreate()
    schema = StructType(
        [
            StructField("timestamp", StringType()),
            StructField("machine_id", StringType()),
            StructField("temperature_c", DoubleType()),
            StructField("vibration_mm_s", DoubleType()),
            StructField("pressure_bar", DoubleType()),
            StructField("power_kw", DoubleType()),
            StructField("rpm", DoubleType()),
            StructField("cycle_time_s", DoubleType()),
            StructField("is_anomaly", IntegerType()),
            StructField("anomaly_type", StringType()),
        ]
    )
    stream = (
        spark.readStream.format("kafka")
        .option("kafka.bootstrap.servers", args.bootstrap)
        .option("subscribe", args.topic)
        .option("startingOffsets", "latest")
        .load()
        .select(from_json(col("value").cast("string"), schema).alias("d"))
        .select("d.*")
        .withColumn("event_time", col("timestamp").cast("timestamp"))
        .withWatermark("event_time", "30 seconds")
    )
    aggregate = stream.groupBy(window("event_time", "30 seconds", "5 seconds"), "machine_id").agg(
        avg("temperature_c").alias("temperature_mean"),
        stddev_pop("vibration_mm_s").alias("vibration_std"),
        avg("pressure_bar").alias("pressure_mean"),
        avg("power_kw").alias("power_mean"),
    )
    query = (
        aggregate.writeStream.format("parquet")
        .outputMode("append")
        .option("checkpointLocation", args.checkpoint)
        .option("path", args.output)
        .start()
    )
    query.awaitTermination()


if __name__ == "__main__":
    main()

