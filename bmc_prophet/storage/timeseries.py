import sqlite3
import threading
from typing import List, Dict, Any, Optional
import time

class TimeSeriesStorage:
    def __init__(self, db_path: str = 'bmc_timeseries.db'):
        self.db_path = db_path
        self._lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                CREATE TABLE IF NOT EXISTS sensor_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bmc_name TEXT,
                    sensor_name TEXT,
                    value REAL,
                    unit TEXT,
                    timestamp INTEGER
                )
            ''')
            
            # Create alerts table
            c.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bmc_name TEXT,
                    alert_type TEXT,
                    severity TEXT,
                    message TEXT,
                    sensor_name TEXT,
                    value REAL,
                    unit TEXT,
                    threshold REAL,
                    timestamp INTEGER
                )
            ''')
            
            # Create actions table
            c.execute('''
                CREATE TABLE IF NOT EXISTS actions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bmc_name TEXT,
                    action_name TEXT,
                    action_type TEXT,
                    parameters TEXT,
                    triggered_by_sensor TEXT,
                    triggered_by_value REAL,
                    triggered_by_unit TEXT,
                    result_status TEXT,
                    result_message TEXT,
                    source TEXT,
                    timestamp INTEGER
                )
            ''')
            
            conn.commit()

    def store_batch(self, bmc_name: str, batch: List[Dict[str, Any]]):
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            for record in batch:
                c.execute('''
                    INSERT INTO sensor_data (bmc_name, sensor_name, value, unit, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    bmc_name,
                    record['sensor_name'],
                    record['value'],
                    record.get('unit', ''),
                    int(record['timestamp'])
                ))
            conn.commit()

    def get_batch(self, bmc_name: str, since: int) -> List[Dict[str, Any]]:
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT sensor_name, value, unit, timestamp FROM sensor_data
                WHERE bmc_name = ? AND timestamp >= ?
                ORDER BY timestamp ASC
            ''', (bmc_name, since))
            rows = c.fetchall()
            return [
                {
                    'sensor_name': row[0],
                    'value': row[1],
                    'unit': row[2],
                    'timestamp': row[3]
                } for row in rows
            ]

    def get_latest(self, bmc_name: str) -> Dict[str, Any]:
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT sensor_name, value, unit, timestamp FROM sensor_data
                WHERE bmc_name = ?
                ORDER BY timestamp DESC
                LIMIT 1
            ''', (bmc_name,))
            row = c.fetchone()
            if row:
                return {
                    'sensor_name': row[0],
                    'value': row[1],
                    'unit': row[2],
                    'timestamp': row[3]
                }
            return {}

    def get_latest_all_sensors(self, bmc_name: str) -> List[Dict[str, Any]]:
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT sensor_name, value, unit, MAX(timestamp) as timestamp
                FROM sensor_data
                WHERE bmc_name = ?
                GROUP BY sensor_name
            ''', (bmc_name,))
            rows = c.fetchall()
            return [
                {
                    'sensor_name': row[0],
                    'value': row[1],
                    'unit': row[2],
                    'timestamp': row[3]
                } for row in rows
            ]

    def get_all_sensor_data(self, bmc_name: str) -> List[Dict[str, Any]]:
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT sensor_name, value, unit, timestamp FROM sensor_data
                WHERE bmc_name = ?
                ORDER BY timestamp DESC
            ''', (bmc_name,))
            rows = c.fetchall()
            return [
                {
                    'sensor_name': row[0],
                    'value': row[1],
                    'unit': row[2],
                    'timestamp': row[3]
                } for row in rows
            ]

    def store_alert(self, alert_data: Dict[str, Any]):
        """Store an alert in the database, preventing duplicates"""
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            
            # Check if we already have an alert for this sensor, level, and timestamp
            c.execute('''
                SELECT id FROM alerts 
                WHERE bmc_name = ? AND sensor_name = ? AND severity = ? AND timestamp = ?
            ''', (
                alert_data.get('bmc', ''),
                alert_data.get('sensor_name', ''),
                alert_data.get('level', ''),  # Use 'level' field from alert_data
                alert_data.get('timestamp', int(time.time()))
            ))
            
            existing_alert = c.fetchone()
            if existing_alert:
                # Alert already exists, don't insert duplicate
                return
            
            # Insert new alert
            c.execute('''
                INSERT INTO alerts (bmc_name, alert_type, severity, message, sensor_name, value, unit, threshold, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                alert_data.get('bmc', ''),
                alert_data.get('type', ''),
                alert_data.get('level', ''),  # Use 'level' field from alert_data
                alert_data.get('message', ''),
                alert_data.get('sensor_name', ''),
                alert_data.get('value', 0),
                alert_data.get('unit', ''),
                alert_data.get('threshold', 0),
                alert_data.get('timestamp', int(time.time()))
            ))
            conn.commit()

    def get_all_alerts(self) -> List[Dict[str, Any]]:
        """Get all alerts from the database"""
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT bmc_name, alert_type, severity, message, sensor_name, value, unit, threshold, timestamp
                FROM alerts
                ORDER BY timestamp DESC
            ''')
            rows = c.fetchall()
            return [
                {
                    'bmc': row[0],
                    'type': row[1],
                    'level': row[2],  # Return as 'level' to match frontend expectations
                    'message': row[3],
                    'sensor': row[4],  # Return as 'sensor' to match frontend expectations
                    'value': row[5],
                    'unit': row[6],
                    'threshold': row[7],
                    'timestamp': row[8]
                } for row in rows
            ]

    def store_action(self, action_data: Dict[str, Any]):
        """Store an action in the database"""
        import json
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            
            # Extract data from the nested action structure
            action_info = action_data.get('action', {})
            result_info = action_data.get('result', {})
            triggered_by = action_info.get('triggered_by', {})
            
            c.execute('''
                INSERT INTO actions (bmc_name, action_name, action_type, parameters, triggered_by_sensor, triggered_by_value, triggered_by_unit, result_status, result_message, source, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                action_data.get('bmc', ''),
                action_info.get('name', ''),
                action_info.get('action', ''),
                json.dumps(action_info.get('params', {})),
                triggered_by.get('sensor_name', ''),
                triggered_by.get('value', 0),
                triggered_by.get('unit', ''),
                result_info.get('status', ''),
                json.dumps(result_info.get('response', {})),
                action_data.get('source', ''),
                action_data.get('timestamp', int(time.time()))
            ))
            conn.commit()

    def get_all_actions(self) -> List[Dict[str, Any]]:
        """Get all actions from the database"""
        import json
        with self._lock, sqlite3.connect(self.db_path) as conn:
            c = conn.cursor()
            c.execute('''
                SELECT bmc_name, action_name, action_type, parameters, triggered_by_sensor, triggered_by_value, triggered_by_unit, result_status, result_message, source, timestamp
                FROM actions
                ORDER BY timestamp DESC
            ''')
            rows = c.fetchall()
            actions = []
            for row in rows:
                try:
                    params = json.loads(row[3]) if row[3] else {}
                    result_response = json.loads(row[8]) if row[8] else {}
                except json.JSONDecodeError:
                    params = {}
                    result_response = {}
                
                actions.append({
                    'bmc': row[0],
                    'action': {
                        'name': row[1],
                        'action': row[2],
                        'params': params,
                        'triggered_by': {
                            'sensor_name': row[4],
                            'value': row[5],
                            'unit': row[6]
                        }
                    },
                    'result': {
                        'status': row[7],
                        'response': result_response
                    },
                    'source': row[9],
                    'timestamp': row[10]
                })
            return actions

    def get_available_bmcs(self) -> List[Dict[str, Any]]:
        """Get all available BMCs and their sensors"""
        try:
            with self._lock, sqlite3.connect(self.db_path) as conn:
                c = conn.cursor()
                c.execute('''
                    SELECT DISTINCT bmc_name, sensor_name
                    FROM sensor_data
                    ORDER BY bmc_name, sensor_name
                ''')
                results = c.fetchall()
                bmc_sensors = {}
                for bmc_name, sensor_name in results:
                    if bmc_name not in bmc_sensors:
                        bmc_sensors[bmc_name] = []
                    bmc_sensors[bmc_name].append(sensor_name)
                bmcs_data = []
                for bmc_name, sensors in bmc_sensors.items():
                    bmcs_data.append({"bmc_name": bmc_name, "sensors": sorted(sensors)})
                return bmcs_data
        except Exception as e:
            print(f"Error getting available BMCs: {e}")
            return []
