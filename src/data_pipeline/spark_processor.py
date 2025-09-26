"""
Spark Streaming Processor for Vertiport Digital Twin

Processes real-time data streams from Kafka and writes curated data
to Delta Lake using the lakehouse architecture.
"""

import logging
from typing import Dict, Any, Optional
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import *
from pyspark.sql.types import *
from delta import *

logger = logging.getLogger(__name__)


class VertiportSparkProcessor:
    """Spark processor for vertiport data streams"""
    
    def __init__(self, app_name: str = "VertiportDataProcessor"):
        self.app_name = app_name
        self.spark: Optional[SparkSession] = None
        self.kafka_bootstrap_servers = "localhost:9092"
        self.delta_path = "s3a://vertiport-delta-lake/"
        
        # Topic configurations
        self.topics = {
            'flight_events': 'vertiport.flight.events',
            'passenger_events': 'vertiport.passenger.events',
            'aircraft_telemetry': 'vertiport.aircraft.telemetry',
            'facility_status': 'vertiport.facility.status'
        }
        
        # Schemas for different event types
        self.schemas = self._define_schemas()
        
        # Create topic-to-schema mapping
        self.schemas_by_topic = {
            self.topics['flight_events']: self.schemas['flight_events'],
            self.topics['passenger_events']: self.schemas['passenger_events'],
            self.topics['aircraft_telemetry']: self.schemas['aircraft_telemetry'],
            self.topics['facility_status']: self.schemas['facility_status']
        }
    
    def _define_schemas(self) -> Dict[str, StructType]:
        """Define schemas for different data streams"""
        
        flight_event_schema = StructType([
            StructField("event_id", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("event_type", StringType(), False),
            StructField("aircraft_id", StringType(), False),
            StructField("flight_number", StringType(), False),
            StructField("vertiport_id", StringType(), False),
            StructField("metadata", StructType([
                StructField("battery_level", DoubleType(), True),
                StructField("passenger_count", IntegerType(), True),
                StructField("weather_conditions", StringType(), True),
                StructField("delay_minutes", IntegerType(), True)
            ]), True)
        ])
        
        passenger_event_schema = StructType([
            StructField("event_id", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("event_type", StringType(), False),
            StructField("passenger_id", StringType(), False),
            StructField("passenger_name", StringType(), True),
            StructField("vertiport_id", StringType(), False),
            StructField("flight_number", StringType(), False),
            StructField("metadata", StructType([
                StructField("arrival_time", TimestampType(), True),
                StructField("queue_position", IntegerType(), True),
                StructField("processing_time_seconds", IntegerType(), True),
                StructField("has_priority", BooleanType(), True)
            ]), True)
        ])
        
        telemetry_schema = StructType([
            StructField("telemetry_id", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("aircraft_id", StringType(), False),
            StructField("vertiport_id", StringType(), False),
            StructField("position", StructType([
                StructField("latitude", DoubleType(), False),
                StructField("longitude", DoubleType(), False),
                StructField("altitude_feet", IntegerType(), False),
                StructField("heading_degrees", IntegerType(), False)
            ]), False),
            StructField("systems", StructType([
                StructField("battery_percentage", DoubleType(), False),
                StructField("battery_temperature_c", DoubleType(), False),
                StructField("motor_temperature_c", DoubleType(), False),
                StructField("rotor_rpm", IntegerType(), False),
                StructField("system_status", StringType(), False)
            ]), False),
            StructField("flight_data", StructType([
                StructField("speed_knots", IntegerType(), False),
                StructField("vertical_speed_fpm", IntegerType(), False),
                StructField("fuel_flow_rate", DoubleType(), False),
                StructField("payload_weight_kg", IntegerType(), False)
            ]), False)
        ])
        
        facility_status_schema = StructType([
            StructField("status_id", StringType(), False),
            StructField("timestamp", TimestampType(), False),
            StructField("vertiport_id", StringType(), False),
            StructField("pads", StructType([
                StructField("landing", StructType([
                    StructField("total", IntegerType(), False),
                    StructField("occupied", IntegerType(), False),
                    StructField("maintenance", IntegerType(), False)
                ]), False),
                StructField("charging", StructType([
                    StructField("total", IntegerType(), False),
                    StructField("occupied", IntegerType(), False),
                    StructField("maintenance", IntegerType(), False)
                ]), False),
                StructField("parking", StructType([
                    StructField("total", IntegerType(), False),
                    StructField("occupied", IntegerType(), False),
                    StructField("maintenance", IntegerType(), False)
                ]), False)
            ]), False),
            StructField("terminal", StructType([
                StructField("passenger_count", IntegerType(), False),
                StructField("security_queue_length", IntegerType(), False),
                StructField("average_wait_time_minutes", DoubleType(), False)
            ]), False),
            StructField("weather", StructType([
                StructField("temperature_c", DoubleType(), False),
                StructField("wind_speed_kph", DoubleType(), False),
                StructField("wind_direction", IntegerType(), False),
                StructField("visibility_km", DoubleType(), False),
                StructField("conditions", StringType(), False)
            ]), False)
        ])
        
        return {
            'flight_events': flight_event_schema,
            'passenger_events': passenger_event_schema,
            'aircraft_telemetry': telemetry_schema,
            'facility_status': facility_status_schema
        }
    
    def initialize_spark(self) -> bool:
        """Initialize Spark session with Delta Lake configuration"""
        try:
            builder = SparkSession.builder \
                .appName(self.app_name) \
                .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension") \
                .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog") \
                .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
                .config("spark.sql.adaptive.enabled", "true") \
                .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
                .config("spark.sql.streaming.checkpointLocation", "/tmp/delta-checkpoints") \
                .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
                .config("spark.hadoop.fs.s3a.fast.upload", "true")
            
            self.spark = configure_spark_with_delta_pip(builder).getOrCreate()
            self.spark.sparkContext.setLogLevel("WARN")
            
            logger.info("Spark session initialized with Delta Lake support")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Spark session: {e}")
            return False
    
    def stop_spark(self) -> None:
        """Stop the Spark session"""
        if self.spark:
            self.spark.stop()
            logger.info("Spark session stopped")
    
    def read_kafka_stream(self, topic: str) -> DataFrame:
        """Read streaming data from Kafka topic"""
        if not self.spark:
            raise RuntimeError("Spark session not initialized")
        
        df = self.spark \
            .readStream \
            .format("kafka") \
            .option("kafka.bootstrap.servers", self.kafka_bootstrap_servers) \
            .option("subscribe", topic) \
            .option("startingOffsets", "latest") \
            .option("failOnDataLoss", "false") \
            .load()
        
        # Parse the JSON value using proper topic-to-schema mapping
        schema = self.schemas_by_topic.get(topic)
        if schema:
            df = df.select(
                col("key").cast("string").alias("message_key"),
                from_json(col("value").cast("string"), schema).alias("data"),
                col("timestamp").alias("kafka_timestamp")
            ).select("message_key", "data.*", "kafka_timestamp")
        
        return df
    
    def process_flight_events(self) -> None:
        """Process flight events stream"""
        df = self.read_kafka_stream(self.topics['flight_events'])
        
        # Add processing timestamp and derived columns
        processed_df = df \
            .withColumn("processing_timestamp", current_timestamp()) \
            .withColumn("year", year(col("timestamp"))) \
            .withColumn("month", month(col("timestamp"))) \
            .withColumn("day", dayofmonth(col("timestamp"))) \
            .withColumn("hour", hour(col("timestamp")))
        
        # Write to Delta Lake with partitioning
        query = processed_df.writeStream \
            .format("delta") \
            .outputMode("append") \
            .option("checkpointLocation", "/tmp/delta-checkpoints/flight-events") \
            .partitionBy("year", "month", "day") \
            .start(f"{self.delta_path}/flight_events")
        
        logger.info("Started flight events processing stream")
        return query
    
    def process_passenger_events(self) -> None:
        """Process passenger events stream"""
        df = self.read_kafka_stream(self.topics['passenger_events'])
        
        # Add processing timestamp and derived columns
        processed_df = df \
            .withColumn("processing_timestamp", current_timestamp()) \
            .withColumn("year", year(col("timestamp"))) \
            .withColumn("month", month(col("timestamp"))) \
            .withColumn("day", dayofmonth(col("timestamp"))) \
            .withColumn("hour", hour(col("timestamp")))
        
        # Write to Delta Lake
        query = processed_df.writeStream \
            .format("delta") \
            .outputMode("append") \
            .option("checkpointLocation", "/tmp/delta-checkpoints/passenger-events") \
            .partitionBy("year", "month", "day") \
            .start(f"{self.delta_path}/passenger_events")
        
        logger.info("Started passenger events processing stream")
        return query
    
    def process_aircraft_telemetry(self) -> None:
        """Process aircraft telemetry stream"""
        df = self.read_kafka_stream(self.topics['aircraft_telemetry'])
        
        # Add processing timestamp and derived columns
        processed_df = df \
            .withColumn("processing_timestamp", current_timestamp()) \
            .withColumn("year", year(col("timestamp"))) \
            .withColumn("month", month(col("timestamp"))) \
            .withColumn("day", dayofmonth(col("timestamp"))) \
            .withColumn("hour", hour(col("timestamp"))) \
            .withColumn("battery_health", 
                when(col("systems.battery_percentage") > 80, "excellent")
                .when(col("systems.battery_percentage") > 60, "good")
                .when(col("systems.battery_percentage") > 30, "fair")
                .otherwise("critical"))
        
        # Write to Delta Lake
        query = processed_df.writeStream \
            .format("delta") \
            .outputMode("append") \
            .option("checkpointLocation", "/tmp/delta-checkpoints/telemetry") \
            .partitionBy("year", "month", "day") \
            .start(f"{self.delta_path}/aircraft_telemetry")
        
        logger.info("Started aircraft telemetry processing stream")
        return query
    
    def process_facility_status(self) -> None:
        """Process facility status stream"""
        df = self.read_kafka_stream(self.topics['facility_status'])
        
        # Add processing timestamp and utilization metrics
        processed_df = df \
            .withColumn("processing_timestamp", current_timestamp()) \
            .withColumn("year", year(col("timestamp"))) \
            .withColumn("month", month(col("timestamp"))) \
            .withColumn("day", dayofmonth(col("timestamp"))) \
            .withColumn("hour", hour(col("timestamp"))) \
            .withColumn("landing_utilization", 
                (col("pads.landing.occupied") / col("pads.landing.total") * 100)) \
            .withColumn("charging_utilization", 
                (col("pads.charging.occupied") / col("pads.charging.total") * 100)) \
            .withColumn("parking_utilization", 
                (col("pads.parking.occupied") / col("pads.parking.total") * 100))
        
        # Write to Delta Lake
        query = processed_df.writeStream \
            .format("delta") \
            .outputMode("append") \
            .option("checkpointLocation", "/tmp/delta-checkpoints/facility-status") \
            .partitionBy("year", "month", "day") \
            .start(f"{self.delta_path}/facility_status")
        
        logger.info("Started facility status processing stream")
        return query
    
    def create_aggregated_views(self) -> None:
        """Create aggregated views and tables for analytics"""
        if not self.spark:
            return
        
        # Create hourly flight summary
        flight_hourly_query = f"""
        CREATE OR REPLACE TABLE delta.`{self.delta_path}/flight_summary_hourly`
        USING DELTA
        PARTITIONED BY (year, month, day)
        AS
        SELECT 
            year, month, day, hour,
            vertiport_id,
            count(*) as total_flights,
            sum(case when event_type = 'arrival' then 1 else 0 end) as arrivals,
            sum(case when event_type = 'departure' then 1 else 0 end) as departures,
            avg(metadata.battery_level) as avg_battery_level,
            sum(metadata.passenger_count) as total_passengers,
            avg(metadata.delay_minutes) as avg_delay_minutes
        FROM delta.`{self.delta_path}/flight_events`
        WHERE date(timestamp) >= current_date() - 7
        GROUP BY year, month, day, hour, vertiport_id
        """
        
        try:
            self.spark.sql(flight_hourly_query)
            logger.info("Created flight summary hourly table")
        except Exception as e:
            logger.error(f"Failed to create aggregated views: {e}")
    
    def start_all_streams(self) -> list:
        """Start all processing streams"""
        queries = []
        
        try:
            queries.append(self.process_flight_events())
            queries.append(self.process_passenger_events())
            queries.append(self.process_aircraft_telemetry())
            queries.append(self.process_facility_status())
            
            logger.info("All data processing streams started")
            return queries
            
        except Exception as e:
            logger.error(f"Failed to start streams: {e}")
            return []
    
    def stop_all_streams(self, queries: list) -> None:
        """Stop all processing streams"""
        for query in queries:
            try:
                query.stop()
            except Exception as e:
                logger.error(f"Failed to stop stream: {e}")
        
        logger.info("All streams stopped")


# Convenience function for standalone usage
def main():
    """Main function to run the Spark processor standalone"""
    processor = VertiportSparkProcessor()
    
    try:
        if processor.initialize_spark():
            queries = processor.start_all_streams()
            
            # Keep the streams running
            for query in queries:
                query.awaitTermination()
                
    except KeyboardInterrupt:
        logger.info("Shutting down processor...")
    finally:
        if 'queries' in locals():
            processor.stop_all_streams(queries)
        processor.stop_spark()


if __name__ == "__main__":
    main()