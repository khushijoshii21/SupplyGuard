
from pyspark import pipelines as dp
from pyspark.sql import functions as F


BRONZE_TABLE = "workspace.supplyguard_bronze.kafka_shipment_events_streaming"


@dp.table(
    name="kafka_shipment_events_live",
    comment="Validated, cleaned and deduplicated Kafka shipment events from SupplyGuard Bronze"
)
def kafka_shipment_events_live():

    return (
        spark.readStream
        .table(BRONZE_TABLE)

        # Extract Kafka message key and JSON fields
        .select(
            F.col("key").alias("kafka_key"),
            "value.*"
        )

        # Validate required fields
        .filter(F.col("event_id").isNotNull())
        .filter(F.col("shipment_id").isNotNull())
        .filter(F.col("po_id").isNotNull())

        # Accept only valid shipment statuses
        .filter(
            F.col("status").isin(
                "DISPATCHED",
                "IN_TRANSIT",
                "DELAYED",
                "DELIVERED"
            )
        )

        # Convert timestamp
        .withColumn(
            "event_timestamp",
            F.to_timestamp("event_timestamp")
        )
        .filter(F.col("event_timestamp").isNotNull())

        # Remove parser metadata
        .drop("_corrupt_record")

        # Deduplicate using unique event ID
        .dropDuplicates(["event_id"])

        # Add processing timestamp
        .withColumn(
            "silver_processed_at",
            F.current_timestamp()
        )

        # Select final Silver columns
        .select(
            "kafka_key",
            "event_id",
            "shipment_id",
            "po_id",
            "status",
            "location",
            "delay_reason",
            "event_timestamp",
            "silver_processed_at"
        )
    )


# SupplyGuard Silver transformation
