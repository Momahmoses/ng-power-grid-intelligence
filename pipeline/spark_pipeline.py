"""
Power Grid Intelligence PySpark Pipeline — Azure Databricks
Mines outage logs, computes MTTR, and identifies reliability patterns.
"""
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window
import os


def get_spark() -> SparkSession:
    return (SparkSession.builder.appName("PowerGridPipeline")
            .config("fs.azure.account.key.<STORAGE_ACCOUNT>.blob.core.windows.net",
                    os.getenv("AZURE_STORAGE_KEY", ""))
            .getOrCreate())


def load_data(spark, path="data/"):
    outages = spark.read.csv(f"{path}outage_logs.csv", header=True, inferSchema=True)
    supply = spark.read.csv(f"{path}supply_stats.csv", header=True, inferSchema=True)
    renewables = spark.read.csv(f"{path}renewable_sites.csv", header=True, inferSchema=True)
    return outages, supply, renewables


def compute_disco_reliability(outages_df):
    """SAIDI, SAIFI, MTTR per DisCo."""
    return (
        outages_df
        .groupBy("disco")
        .agg(
            F.count("*").alias("total_outages"),
            F.avg("duration_hours").alias("mttr_hours"),
            F.sum("customers_affected").alias("total_customers_affected"),
            F.sum("mw_lost").alias("total_mw_lost"),
            F.countDistinct("cause").alias("cause_variety"),
            F.avg(F.col("duration_hours") * F.col("customers_affected")).alias("saidi_proxy"),
        )
        .withColumn(
            "reliability_tier",
            F.when(F.col("mttr_hours") < 4, "Good")
             .when(F.col("mttr_hours") < 8, "Fair")
             .otherwise("Poor")
        )
    )


def compute_state_supply_trends(supply_df):
    w = Window.partitionBy("state").orderBy("month")
    return (
        supply_df
        .withColumn("timestamp", F.to_timestamp("month"))
        .withColumn("prev_hours", F.lag("avg_hours_per_day").over(w))
        .withColumn("supply_trend",
                    F.col("avg_hours_per_day") - F.col("prev_hours"))
        .withColumn(
            "supply_category",
            F.when(F.col("avg_hours_per_day") >= 12, "Stable")
             .when(F.col("avg_hours_per_day") >= 8, "Intermittent")
             .otherwise("Unreliable")
        )
    )


def identify_renewable_hotspots(renewables_df, threshold: float = 0.7):
    return (
        renewables_df
        .filter(F.col("suitability_score") >= threshold)
        .orderBy(F.col("suitability_score").desc())
    )


if __name__ == "__main__":
    spark = get_spark()
    outages, supply, renewables = load_data(spark)
    reliability = compute_disco_reliability(outages)
    reliability.show(12)
    hotspots = identify_renewable_hotspots(renewables)
    hotspots.show(10)
    supply_trends = compute_state_supply_trends(supply)
    supply_trends.show(5)
    spark.stop()
