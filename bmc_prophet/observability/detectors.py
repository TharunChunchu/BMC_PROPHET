from .sensors import Sensor, SensorRecord, load_sensors
from typing import List, Dict, Any
import time

# Example: threshold breach detector

def detect_threshold_breaches(records: List[SensorRecord], sensors: List[Sensor]) -> List[Dict[str, Any]]:
    alerts = []
    sensor_map = {s.name: s for s in sensors}
    
    for rec in records:
        sensor = sensor_map.get(rec.sensor_name)
        if not sensor:
            continue
        
        # Determine the highest severity level for this sensor value
        highest_level = None
        highest_threshold = None
        
        # Check thresholds in order of severity (critical first, then warning)
        if 'critical' in sensor.thresholds and rec.value >= float(sensor.thresholds['critical']):
            highest_level = 'critical'
            highest_threshold = sensor.thresholds['critical']
        elif 'warning' in sensor.thresholds and rec.value >= float(sensor.thresholds['warning']):
            highest_level = 'warning'
            highest_threshold = sensor.thresholds['warning']
        
        # Create only one alert for the highest applicable level
        if highest_level:
            # Determine unit based on sensor type
            unit = 'C' if sensor.type == 'temperature' else 'RPM' if sensor.type == 'fan' else ''
            
            # Create descriptive message
            message = f"{rec.sensor_name} {highest_level.upper()}: {rec.value}{unit} exceeds threshold {highest_threshold}{unit}"
            
            alerts.append({
                'sensor_name': rec.sensor_name,  # Use 'sensor_name' to match store_alert expectations
                'type': 'threshold_breach',
                'level': highest_level,
                'message': message,
                'value': rec.value,
                'unit': unit,
                'threshold': highest_threshold,
                'timestamp': rec.timestamp
            })
    
    return alerts

# Example: missing data detector

def detect_missing_data(records: List[SensorRecord], sensors: List[Sensor], window: int = 60) -> List[Dict[str, Any]]:
    now = int(time.time())
    seen = {r.sensor_name for r in records}
    alerts = []
    for s in sensors:
        if s.name not in seen:
            alerts.append({
                'sensor_name': s.name,
                'type': 'missing_data',
                'level': 'warning',
                'message': f"No data received from {s.name} sensor",
                'value': 0,
                'unit': '',
                'threshold': 0,
                'timestamp': now
            })
    return alerts
