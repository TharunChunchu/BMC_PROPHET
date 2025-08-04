import yaml
from dataclasses import dataclass
from typing import List, Dict, Any
import os

@dataclass
class Sensor:
    name: str
    type: str
    path: str
    thresholds: Dict[str, float]

@dataclass
class SensorRecord:
    sensor_name: str
    value: float
    unit: str
    timestamp: int


def load_sensors(config_path: str = None) -> List[Sensor]:
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '../config/observability.yaml')
    with open(config_path, 'r') as f:
        cfg = yaml.safe_load(f)
    sensors = []
    for s in cfg.get('sensors', []):
        sensors.append(Sensor(
            name=s['name'],
            type=s['type'],
            path=s['path'],
            thresholds=s.get('thresholds', {})
        ))
    return sensors
