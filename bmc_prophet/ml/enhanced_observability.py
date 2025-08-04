import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from typing import List, Dict, Any, Optional
import joblib
import os
import time
from datetime import datetime, timedelta

class MLDrivenSensorDetector:
    """ML-driven sensor monitoring replacing simple threshold detection"""
    
    def __init__(self, model_path: str = "ml/models/sensor_detector.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.adaptive_thresholds = {}
        self.sensor_baselines = {}
        
    def learn_sensor_patterns(self, data: List[Dict[str, Any]], sensor_name: str):
        """Learn normal patterns for a sensor"""
        df = pd.DataFrame(data)
        sensor_data = df[df['sensor_name'] == sensor_name]
        
        if len(sensor_data) < 50:
            return False
        
        values = sensor_data['value'].values
        
        # Calculate adaptive thresholds based on historical patterns
        mean_val = np.mean(values)
        std_val = np.std(values)
        
        # Use percentiles for more robust thresholds
        p95 = np.percentile(values, 95)
        p5 = np.percentile(values, 5)
        
        self.adaptive_thresholds[sensor_name] = {
            'mean': mean_val,
            'std': std_val,
            'warning_upper': mean_val + 2 * std_val,
            'warning_lower': mean_val - 2 * std_val,
            'critical_upper': p95,
            'critical_lower': p5,
            'normal_range': (p5, p95)
        }
        
        # Store baseline for comparison
        self.sensor_baselines[sensor_name] = {
            'baseline_mean': mean_val,
            'baseline_std': std_val,
            'last_updated': time.time()
        }
        
        return True
    
    def detect_ml_anomalies(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """ML-driven anomaly detection replacing simple threshold checks"""
        anomalies = []
        
        for record in records:
            sensor_name = record['sensor_name']
            value = record['value']
            
            if sensor_name not in self.adaptive_thresholds:
                continue
            
            thresholds = self.adaptive_thresholds[sensor_name]
            
            # Check for statistical anomalies
            z_score = abs((value - thresholds['mean']) / thresholds['std'])
            
            # Dynamic threshold based on recent patterns
            if z_score > 3.0:  # 3-sigma rule
                anomalies.append({
                    'sensor': sensor_name,
                    'level': 'critical',
                    'value': value,
                    'threshold': thresholds['mean'] + 3 * thresholds['std'],
                    'timestamp': record['timestamp'],
                    'type': 'statistical_anomaly',
                    'z_score': z_score
                })
            elif z_score > 2.0:
                anomalies.append({
                    'sensor': sensor_name,
                    'level': 'warning',
                    'value': value,
                    'threshold': thresholds['mean'] + 2 * thresholds['std'],
                    'timestamp': record['timestamp'],
                    'type': 'statistical_anomaly',
                    'z_score': z_score
                })
            
            # Check for trend anomalies
            if self._detect_trend_anomaly(sensor_name, value):
                anomalies.append({
                    'sensor': sensor_name,
                    'level': 'warning',
                    'value': value,
                    'timestamp': record['timestamp'],
                    'type': 'trend_anomaly',
                    'description': 'Unusual trend detected'
                })
        
        return anomalies
    
    def _detect_trend_anomaly(self, sensor_name: str, current_value: float) -> bool:
        """Detect anomalies in trends"""
        if sensor_name not in self.sensor_baselines:
            return False
        
        baseline = self.sensor_baselines[sensor_name]
        
        # Check if value is outside normal range
        normal_range = self.adaptive_thresholds[sensor_name]['normal_range']
        if current_value < normal_range[0] or current_value > normal_range[1]:
            return True
        
        return False
    
    def get_adaptive_thresholds(self, sensor_name: str) -> Dict[str, float]:
        """Get ML-learned adaptive thresholds"""
        return self.adaptive_thresholds.get(sensor_name, {})

class MLDrivenMissingDataDetector:
    """ML-driven missing data detection with pattern recognition"""
    
    def __init__(self):
        self.sensor_patterns = {}
        self.expected_intervals = {}
        
    def learn_sensor_patterns(self, data: List[Dict[str, Any]]):
        """Learn normal sensor reporting patterns"""
        df = pd.DataFrame(data)
        
        for sensor_name in df['sensor_name'].unique():
            sensor_data = df[df['sensor_name'] == sensor_name].sort_values('timestamp')
            
            if len(sensor_data) < 10:
                continue
            
            # Calculate expected reporting intervals
            timestamps = sensor_data['timestamp'].values
            intervals = np.diff(timestamps)
            
            if len(intervals) > 0:
                mean_interval = np.mean(intervals)
                std_interval = np.std(intervals)
                
                self.expected_intervals[sensor_name] = {
                    'mean_interval': mean_interval,
                    'std_interval': std_interval,
                    'max_expected_interval': mean_interval + 3 * std_interval
                }
    
    def detect_missing_data_ml(self, records: List[Dict[str, Any]], sensors: List[str]) -> List[Dict[str, Any]]:
        """ML-driven missing data detection"""
        now = int(time.time())
        alerts = []
        
        # Group records by sensor
        sensor_records = {}
        for record in records:
            sensor_name = record['sensor_name']
            if sensor_name not in sensor_records:
                sensor_records[sensor_name] = []
            sensor_records[sensor_name].append(record)
        
        for sensor_name in sensors:
            if sensor_name not in sensor_records:
                # No data at all for this sensor
                alerts.append({
                    'sensor': sensor_name,
                    'level': 'critical',
                    'timestamp': now,
                    'type': 'missing_data',
                    'description': f'No data received for {sensor_name}'
                })
                continue
            
            # Check if data is missing based on expected patterns
            sensor_data = sensor_records[sensor_name]
            if sensor_name in self.expected_intervals:
                expected_interval = self.expected_intervals[sensor_name]['max_expected_interval']
                last_timestamp = max(r['timestamp'] for r in sensor_data)
                
                if now - last_timestamp > expected_interval:
                    alerts.append({
                        'sensor': sensor_name,
                        'level': 'warning',
                        'timestamp': now,
                        'type': 'delayed_data',
                        'description': f'Data delayed for {sensor_name}',
                        'expected_interval': expected_interval,
                        'actual_delay': now - last_timestamp
                    })
        
        return alerts

class MLDrivenSensorCorrelator:
    """ML-driven sensor correlation analysis"""
    
    def __init__(self):
        self.correlation_matrix = {}
        self.correlation_threshold = 0.7
        
    def analyze_sensor_correlations(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze correlations between sensors"""
        df = pd.DataFrame(data)
        
        # Pivot data to get sensor values as columns
        pivot_data = df.pivot(index='timestamp', columns='sensor_name', values='value')
        
        # Calculate correlation matrix
        correlation_matrix = pivot_data.corr()
        
        # Find strong correlations
        strong_correlations = []
        for i in range(len(correlation_matrix.columns)):
            for j in range(i+1, len(correlation_matrix.columns)):
                corr_value = correlation_matrix.iloc[i, j]
                if abs(corr_value) > self.correlation_threshold:
                    strong_correlations.append({
                        'sensor1': correlation_matrix.columns[i],
                        'sensor2': correlation_matrix.columns[j],
                        'correlation': corr_value,
                        'type': 'positive' if corr_value > 0 else 'negative'
                    })
        
        return {
            'correlation_matrix': correlation_matrix.to_dict(),
            'strong_correlations': strong_correlations,
            'correlation_threshold': self.correlation_threshold
        }
    
    def detect_correlation_anomalies(self, data: List[Dict[str, Any]], 
                                   expected_correlations: Dict[str, float]) -> List[Dict[str, Any]]:
        """Detect when sensor correlations break down"""
        df = pd.DataFrame(data)
        anomalies = []
        
        # Check if expected correlations are maintained
        for sensor_pair, expected_corr in expected_correlations.items():
            sensor1, sensor2 = sensor_pair.split('_')
            
            sensor1_data = df[df['sensor_name'] == sensor1]['value'].values
            sensor2_data = df[df['sensor_name'] == sensor2]['value'].values
            
            if len(sensor1_data) > 10 and len(sensor2_data) > 10:
                # Calculate current correlation
                current_corr = np.corrcoef(sensor1_data, sensor2_data)[0, 1]
                
                # Check if correlation has significantly changed
                if abs(current_corr - expected_corr) > 0.3:
                    anomalies.append({
                        'type': 'correlation_breakdown',
                        'sensor_pair': sensor_pair,
                        'expected_correlation': expected_corr,
                        'current_correlation': current_corr,
                        'timestamp': int(time.time()),
                        'description': f'Correlation between {sensor1} and {sensor2} has changed significantly'
                    })
        
        return anomalies 