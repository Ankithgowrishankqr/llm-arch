"""
Delta Lake Manager for Vertiport Digital Twin

Manages Delta Lake operations including:
- Table creation and schema management
- Data quality checks and constraints
- Versioning and time travel capabilities
- Optimization and maintenance
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import *
from delta.tables import DeltaTable
from delta import *

logger = logging.getLogger(__name__)


class VertiportDeltaManager:
    """Manages Delta Lake operations for vertiport data"""
    
    def __init__(self, spark: SparkSession, base_path: str = "s3a://vertiport-delta-lake/"):
        self.spark = spark
        self.base_path = base_path.rstrip('/')
        
        # Table paths
        self.tables = {
            'flight_events': f"{self.base_path}/flight_events",
            'passenger_events': f"{self.base_path}/passenger_events",
            'aircraft_telemetry': f"{self.base_path}/aircraft_telemetry",
            'facility_status': f"{self.base_path}/facility_status",
            'flight_summary_hourly': f"{self.base_path}/flight_summary_hourly",
            'operational_metrics': f"{self.base_path}/operational_metrics"
        }
    
    def create_tables(self) -> bool:
        """Create all Delta tables with proper schemas"""
        try:
            self._create_flight_events_table()
            self._create_passenger_events_table()
            self._create_aircraft_telemetry_table()
            self._create_facility_status_table()
            self._create_operational_metrics_table()
            
            logger.info("All Delta tables created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            return False
    
    def _create_flight_events_table(self) -> None:
        """Create flight events table"""
        schema_sql = f"""
        CREATE TABLE IF NOT EXISTS delta.`{self.tables['flight_events']}` (
            event_id STRING NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            event_type STRING NOT NULL,
            aircraft_id STRING NOT NULL,
            flight_number STRING NOT NULL,
            vertiport_id STRING NOT NULL,
            metadata STRUCT<
                battery_level: DOUBLE,
                passenger_count: INT,
                weather_conditions: STRING,
                delay_minutes: INT
            >,
            processing_timestamp TIMESTAMP NOT NULL,
            year INT NOT NULL,
            month INT NOT NULL,
            day INT NOT NULL,
            hour INT NOT NULL
        ) USING DELTA
        PARTITIONED BY (year, month, day)
        TBLPROPERTIES (
            'delta.autoOptimize.optimizeWrite' = 'true',
            'delta.autoOptimize.autoCompact' = 'true',
            'delta.logRetentionDuration' = 'interval 30 days',
            'delta.deletedFileRetentionDuration' = 'interval 7 days'
        )
        """
        
        self.spark.sql(schema_sql)
        
        # Add constraints
        self.spark.sql(f"""
        ALTER TABLE delta.`{self.tables['flight_events']}`
        ADD CONSTRAINT valid_event_type 
        CHECK (event_type IN ('arrival', 'departure', 'landing', 'takeoff', 'delay'))
        """)
        
        logger.info("Flight events table created")
    
    def _create_passenger_events_table(self) -> None:
        """Create passenger events table"""
        schema_sql = f"""
        CREATE TABLE IF NOT EXISTS delta.`{self.tables['passenger_events']}` (
            event_id STRING NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            event_type STRING NOT NULL,
            passenger_id STRING NOT NULL,
            passenger_name STRING,
            vertiport_id STRING NOT NULL,
            flight_number STRING NOT NULL,
            metadata STRUCT<
                arrival_time: TIMESTAMP,
                queue_position: INT,
                processing_time_seconds: INT,
                has_priority: BOOLEAN
            >,
            processing_timestamp TIMESTAMP NOT NULL,
            year INT NOT NULL,
            month INT NOT NULL,
            day INT NOT NULL,
            hour INT NOT NULL
        ) USING DELTA
        PARTITIONED BY (year, month, day)
        TBLPROPERTIES (
            'delta.autoOptimize.optimizeWrite' = 'true',
            'delta.autoOptimize.autoCompact' = 'true'
        )
        """
        
        self.spark.sql(schema_sql)
        
        # Add constraints
        self.spark.sql(f"""
        ALTER TABLE delta.`{self.tables['passenger_events']}`
        ADD CONSTRAINT valid_passenger_event_type 
        CHECK (event_type IN ('arrival', 'security_start', 'security_complete', 'boarding', 'departure'))
        """)
        
        logger.info("Passenger events table created")
    
    def _create_aircraft_telemetry_table(self) -> None:
        """Create aircraft telemetry table"""
        schema_sql = f"""
        CREATE TABLE IF NOT EXISTS delta.`{self.tables['aircraft_telemetry']}` (
            telemetry_id STRING NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            aircraft_id STRING NOT NULL,
            vertiport_id STRING NOT NULL,
            position STRUCT<
                latitude: DOUBLE,
                longitude: DOUBLE,
                altitude_feet: INT,
                heading_degrees: INT
            > NOT NULL,
            systems STRUCT<
                battery_percentage: DOUBLE,
                battery_temperature_c: DOUBLE,
                motor_temperature_c: DOUBLE,
                rotor_rpm: INT,
                system_status: STRING
            > NOT NULL,
            flight_data STRUCT<
                speed_knots: INT,
                vertical_speed_fpm: INT,
                fuel_flow_rate: DOUBLE,
                payload_weight_kg: INT
            > NOT NULL,
            battery_health STRING,
            processing_timestamp TIMESTAMP NOT NULL,
            year INT NOT NULL,
            month INT NOT NULL,
            day INT NOT NULL,
            hour INT NOT NULL
        ) USING DELTA
        PARTITIONED BY (year, month, day)
        TBLPROPERTIES (
            'delta.autoOptimize.optimizeWrite' = 'true',
            'delta.autoOptimize.autoCompact' = 'true'
        )
        """
        
        self.spark.sql(schema_sql)
        
        # Add constraints
        self.spark.sql(f"""
        ALTER TABLE delta.`{self.tables['aircraft_telemetry']}`
        ADD CONSTRAINT valid_battery_percentage 
        CHECK (systems.battery_percentage >= 0 AND systems.battery_percentage <= 100)
        """)
        
        logger.info("Aircraft telemetry table created")
    
    def _create_facility_status_table(self) -> None:
        """Create facility status table"""
        schema_sql = f"""
        CREATE TABLE IF NOT EXISTS delta.`{self.tables['facility_status']}` (
            status_id STRING NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            vertiport_id STRING NOT NULL,
            pads STRUCT<
                landing: STRUCT<total: INT, occupied: INT, maintenance: INT>,
                charging: STRUCT<total: INT, occupied: INT, maintenance: INT>,
                parking: STRUCT<total: INT, occupied: INT, maintenance: INT>
            > NOT NULL,
            terminal STRUCT<
                passenger_count: INT,
                security_queue_length: INT,
                average_wait_time_minutes: DOUBLE
            > NOT NULL,
            weather STRUCT<
                temperature_c: DOUBLE,
                wind_speed_kph: DOUBLE,
                wind_direction: INT,
                visibility_km: DOUBLE,
                conditions: STRING
            > NOT NULL,
            landing_utilization DOUBLE,
            charging_utilization DOUBLE,
            parking_utilization DOUBLE,
            processing_timestamp TIMESTAMP NOT NULL,
            year INT NOT NULL,
            month INT NOT NULL,
            day INT NOT NULL,
            hour INT NOT NULL
        ) USING DELTA
        PARTITIONED BY (year, month, day)
        TBLPROPERTIES (
            'delta.autoOptimize.optimizeWrite' = 'true',
            'delta.autoOptimize.autoCompact' = 'true'
        )
        """
        
        self.spark.sql(schema_sql)
        logger.info("Facility status table created")
    
    def _create_operational_metrics_table(self) -> None:
        """Create operational metrics aggregation table"""
        schema_sql = f"""
        CREATE TABLE IF NOT EXISTS delta.`{self.tables['operational_metrics']}` (
            metric_id STRING NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            vertiport_id STRING NOT NULL,
            time_period STRING NOT NULL,
            metrics STRUCT<
                total_flights: INT,
                total_passengers: INT,
                avg_turnaround_time_minutes: DOUBLE,
                avg_passenger_wait_time_minutes: DOUBLE,
                peak_passenger_load: INT,
                charging_utilization_avg: DOUBLE,
                operational_efficiency_score: DOUBLE,
                delay_rate_percentage: DOUBLE
            > NOT NULL,
            year INT NOT NULL,
            month INT NOT NULL,
            day INT NOT NULL
        ) USING DELTA
        PARTITIONED BY (year, month, day)
        TBLPROPERTIES (
            'delta.autoOptimize.optimizeWrite' = 'true',
            'delta.autoOptimize.autoCompact' = 'true'
        )
        """
        
        self.spark.sql(schema_sql)
        logger.info("Operational metrics table created")
    
    def vacuum_tables(self, retention_hours: int = 168) -> None:
        """Vacuum Delta tables to remove old files"""
        for table_name, table_path in self.tables.items():
            try:
                delta_table = DeltaTable.forPath(self.spark, table_path)
                delta_table.vacuum(retention_hours)
                logger.info(f"Vacuumed table {table_name}")
            except Exception as e:
                logger.warning(f"Failed to vacuum table {table_name}: {e}")
    
    def optimize_tables(self) -> None:
        """Optimize Delta tables for better query performance"""
        for table_name, table_path in self.tables.items():
            try:
                self.spark.sql(f"OPTIMIZE delta.`{table_path}`")
                logger.info(f"Optimized table {table_name}")
            except Exception as e:
                logger.warning(f"Failed to optimize table {table_name}: {e}")
    
    def get_table_history(self, table_name: str, limit: int = 10) -> DataFrame:
        """Get version history for a Delta table"""
        if table_name not in self.tables:
            raise ValueError(f"Unknown table: {table_name}")
        
        return self.spark.sql(f"DESCRIBE HISTORY delta.`{self.tables[table_name]}` LIMIT {limit}")
    
    def time_travel_query(self, table_name: str, version: Optional[int] = None, 
                         timestamp: Optional[str] = None) -> DataFrame:
        """Query a Delta table at a specific version or timestamp"""
        if table_name not in self.tables:
            raise ValueError(f"Unknown table: {table_name}")
        
        table_path = self.tables[table_name]
        
        if version is not None:
            return self.spark.read.format("delta").option("versionAsOf", version).load(table_path)
        elif timestamp is not None:
            return self.spark.read.format("delta").option("timestampAsOf", timestamp).load(table_path)
        else:
            raise ValueError("Either version or timestamp must be provided")
    
    def get_data_quality_metrics(self) -> Dict[str, Any]:
        """Get data quality metrics across all tables"""
        metrics = {}
        
        for table_name, table_path in self.tables.items():
            try:
                df = self.spark.read.format("delta").load(table_path)
                
                # Calculate basic metrics
                row_count = df.count()
                null_counts = {col: df.filter(f.col(col).isNull()).count() 
                              for col in df.columns}
                
                metrics[table_name] = {
                    'row_count': row_count,
                    'null_counts': null_counts,
                    'last_updated': datetime.now().isoformat()
                }
                
            except Exception as e:
                logger.warning(f"Failed to get metrics for {table_name}: {e}")
                metrics[table_name] = {'error': str(e)}
        
        return metrics
    
    def create_view_for_analytics(self) -> None:
        """Create views for common analytics queries"""
        
        # Operational dashboard view
        dashboard_view = f"""
        CREATE OR REPLACE VIEW operational_dashboard AS
        SELECT 
            f.vertiport_id,
            f.hour,
            COUNT(DISTINCT f.aircraft_id) as active_aircraft,
            COUNT(DISTINCT p.passenger_id) as total_passengers,
            AVG(fs.charging_utilization) as avg_charging_utilization,
            AVG(fs.terminal.security_queue_length) as avg_security_queue,
            AVG(fs.terminal.average_wait_time_minutes) as avg_wait_time
        FROM delta.`{self.tables['flight_events']}` f
        LEFT JOIN delta.`{self.tables['passenger_events']}` p 
            ON f.vertiport_id = p.vertiport_id AND f.hour = p.hour
        LEFT JOIN delta.`{self.tables['facility_status']}` fs 
            ON f.vertiport_id = fs.vertiport_id AND f.hour = fs.hour
        WHERE f.timestamp >= current_timestamp() - interval 24 hours
        GROUP BY f.vertiport_id, f.hour
        ORDER BY f.hour DESC
        """
        
        try:
            self.spark.sql(dashboard_view)
            logger.info("Created operational dashboard view")
        except Exception as e:
            logger.error(f"Failed to create analytics view: {e}")
    
    def export_data(self, table_name: str, format: str = "parquet", 
                   filter_condition: Optional[str] = None) -> str:
        """Export table data to specified format"""
        if table_name not in self.tables:
            raise ValueError(f"Unknown table: {table_name}")
        
        df = self.spark.read.format("delta").load(self.tables[table_name])
        
        if filter_condition:
            df = df.filter(filter_condition)
        
        export_path = f"{self.base_path}/exports/{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        df.write.format(format).mode("overwrite").save(export_path)
        
        logger.info(f"Exported {table_name} to {export_path}")
        return export_path


# Convenience functions
def create_delta_manager(spark: SparkSession, base_path: str = "s3a://vertiport-delta-lake/") -> VertiportDeltaManager:
    """Create and initialize a Delta manager"""
    manager = VertiportDeltaManager(spark, base_path)
    manager.create_tables()
    return manager