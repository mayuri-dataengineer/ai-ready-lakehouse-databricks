"""Lakehouse pipeline for Databricks: Bronze -> Silver -> Gold.

Insurance claims example with sample data. The ideas are the point:
quarantine bad rows with a reason, reconcile counts, publish one Gold table.
"""
from pyspark.sql import DataFrame, SparkSession, functions as F


def ingest_bronze(spark: SparkSession, source_path: str,
                  bronze_table: str, checkpoint_path: str):
    """Auto Loader reads new files as they land and writes raw Delta."""
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.schemaLocation", f"{checkpoint_path}/schema")
        .load(source_path)
        .withColumn("_ingested_at", F.current_timestamp())
        .writeStream.format("delta")
        .option("checkpointLocation", checkpoint_path)
        .toTable(bronze_table)
    )


def split_silver(bronze: DataFrame):
    """Return (valid, quarantine). Bad rows keep a clear reason."""
    deduped = bronze.dropDuplicates(["claim_id"])
    is_valid = (
        F.col("member_id").isNotNull()
        & F.col("claim_amount").isNotNull()
        & (F.col("claim_amount") >= 0)
    )
    valid = deduped.filter(is_valid)
    quarantine = deduped.filter(~is_valid).withColumn(
        "_quarantine_reason",
        F.when(F.col("member_id").isNull(), "missing member_id")
         .when(F.col("claim_amount").isNull(), "missing claim_amount")
         .otherwise("negative claim_amount"),
    )
    return valid, quarantine


def build_gold(silver: DataFrame) -> DataFrame:
    """One row per plan and month. This is what BI and AI read."""
    return (
        silver.groupBy("plan_id", F.date_trunc("month", "claim_date").alias("claim_month"))
        .agg(
            F.count("*").alias("claim_count"),
            F.sum("claim_amount").alias("total_claim_amount"),
            F.countDistinct("member_id").alias("member_count"),
        )
    )


def check_reconciliation(source_count: int, silver_count: int, quarantine_count: int) -> None:
    """Fail loudly if a row disappeared between layers."""
    if source_count != silver_count + quarantine_count:
        raise ValueError(
            f"Reconciliation failed: source={source_count}, "
            f"silver={silver_count}, quarantine={quarantine_count}"
        )
