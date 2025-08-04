import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from typing import List, Dict, Any, Optional, Tuple
import joblib
import os
import time
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SecurityAnomalyDetector:
    """Detects security-related anomalies in BMC data"""
    
    def __init__(self):
        self.access_patterns = {}
        self.suspicious_activities = []
        self.model = None
        self.scaler = StandardScaler()
        
    def detect_access_anomalies(self, access_logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect anomalous access patterns"""
        anomalies = []
        
        if not access_logs:
            return anomalies
        
        df = pd.DataFrame(access_logs)
        
        # Analyze access frequency
        if 'timestamp' in df.columns and 'user' in df.columns:
            # Group by user and time window
            df['hour'] = pd.to_datetime(df['timestamp'], unit='s').dt.hour
            user_hour_counts = df.groupby(['user', 'hour']).size().reset_index(name='count')
            
            # Detect unusual access times
            for user in df['user'].unique():
                user_data = user_hour_counts[user_hour_counts['user'] == user]
                if len(user_data) > 0:
                    avg_count = user_data['count'].mean()
                    std_count = user_data['count'].std()
                    
                    # Flag unusual access patterns
                    unusual_hours = user_data[user_data['count'] > avg_count + 2*std_count]
                    for _, row in unusual_hours.iterrows():
                        anomalies.append({
                            'type': 'access_frequency',
                            'user': user,
                            'hour': row['hour'],
                            'count': row['count'],
                            'expected_max': avg_count + 2*std_count,
                            'severity': 'medium',
                            'description': f'Unusual access frequency for user {user} at hour {row["hour"]}'
                        })
        
        # Detect failed authentication attempts
        if 'status' in df.columns:
            failed_attempts = df[df['status'] == 'failed']
            if len(failed_attempts) > 5:
                anomalies.append({
                    'type': 'auth_failure',
                    'count': len(failed_attempts),
                    'severity': 'high',
                    'description': f'Multiple failed authentication attempts detected'
                })
        
        return anomalies
    
    def detect_version_mismatches(self, bmc_versions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect version mismatches and security vulnerabilities"""
        anomalies = []
        
        if not bmc_versions:
            return anomalies
        
        # Check for outdated versions
        current_time = time.time()
        for bmc in bmc_versions:
            if 'last_update' in bmc and 'version' in bmc:
                days_since_update = (current_time - bmc['last_update']) / (24 * 3600)
                
                if days_since_update > 90:  # 3 months
                    anomalies.append({
                        'type': 'outdated_version',
                        'bmc': bmc.get('name', 'Unknown'),
                        'version': bmc['version'],
                        'days_since_update': int(days_since_update),
                        'severity': 'high',
                        'description': f'BMC {bmc.get("name", "Unknown")} has outdated firmware'
                    })
        
        return anomalies

class PerformanceAnomalyDetector:
    """Detects performance-related anomalies"""
    
    def __init__(self):
        self.baseline_metrics = {}
        self.performance_thresholds = {
            'cpu_utilization': 90,
            'memory_utilization': 85,
            'response_time': 1000,  # ms
            'error_rate': 0.05
        }
    
    def detect_performance_anomalies(self, performance_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect performance anomalies"""
        anomalies = []
        
        if not performance_data:
            return anomalies
        
        df = pd.DataFrame(performance_data)
        
        # Detect high resource utilization
        for metric in ['cpu_utilization', 'memory_utilization']:
            if metric in df.columns:
                high_util = df[df[metric] > self.performance_thresholds[metric]]
                if len(high_util) > 0:
                    anomalies.append({
                        'type': 'high_utilization',
                        'metric': metric,
                        'max_value': high_util[metric].max(),
                        'threshold': self.performance_thresholds[metric],
                        'severity': 'medium',
                        'description': f'High {metric} detected'
                    })
        
        # Detect response time anomalies
        if 'response_time' in df.columns:
            slow_responses = df[df['response_time'] > self.performance_thresholds['response_time']]
            if len(slow_responses) > 0:
                anomalies.append({
                    'type': 'slow_response',
                    'max_response_time': slow_responses['response_time'].max(),
                    'threshold': self.performance_thresholds['response_time'],
                    'severity': 'medium',
                    'description': 'Slow response times detected'
                })
        
        # Detect error rate spikes
        if 'error_rate' in df.columns:
            high_errors = df[df['error_rate'] > self.performance_thresholds['error_rate']]
            if len(high_errors) > 0:
                anomalies.append({
                    'type': 'high_error_rate',
                    'max_error_rate': high_errors['error_rate'].max(),
                    'threshold': self.performance_thresholds['error_rate'],
                    'severity': 'high',
                    'description': 'High error rate detected'
                })
        
        return anomalies

class SystemHealthAnomalyDetector:
    """Detects system health anomalies using ML"""
    
    def __init__(self, model_path: str = "ml/models/health_anomaly_detector.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'cpu_temp_mean', 'cpu_temp_std', 'cpu_temp_trend',
            'fan_speed_mean', 'fan_speed_std', 'fan_speed_trend',
            'power_consumption_mean', 'power_consumption_std',
            'ambient_temp_mean', 'ambient_temp_std'
        ]
    
    def extract_health_features(self, data: List[Dict[str, Any]]) -> np.ndarray:
        """Extract features for health anomaly detection"""
        df = pd.DataFrame(data)
        
        if len(df) < 20:
            return np.array([])
        
        features = []
        
        # Group by sensor type
        for sensor_type in ['CPU_Temperature', 'Fan1', 'Fan2', 'Power_Consumption', 'Ambient_Temperature']:
            sensor_data = df[df['sensor_name'] == sensor_type]
            
            if len(sensor_data) >= 10:
                values = sensor_data['value'].values
                
                # Calculate statistical features
                mean_val = np.mean(values)
                std_val = np.std(values)
                
                # Calculate trend (simple linear regression slope)
                if len(values) > 1:
                    x = np.arange(len(values))
                    trend = np.polyfit(x, values, 1)[0]
                else:
                    trend = 0
                
                features.extend([mean_val, std_val, trend])
            else:
                features.extend([0, 0, 0])
        
        return np.array(features)
    
    def train(self, data: List[Dict[str, Any]], labels: List[int] = None):
        """Train the health anomaly detector"""
        X = []
        
        # Create sliding windows for training
        window_size = 20
        for i in range(window_size, len(data)):
            window_data = data[i-window_size:i]
            features = self.extract_health_features(window_data)
            if len(features) > 0:
                X.append(features)
        
        if len(X) < 10:
            print("Insufficient data for training health anomaly detector")
            return False
        
        X = np.array(X)
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train isolation forest
        self.model = IsolationForest(contamination=0.1, random_state=42)
        self.model.fit(X_scaled)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump((self.model, self.scaler), self.model_path)
        
        print("Health anomaly detector trained successfully")
        return True
    
    def detect_health_anomalies(self, recent_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect health anomalies in recent data"""
        anomalies = []
        
        if self.model is None:
            try:
                self.model, self.scaler = joblib.load(self.model_path)
            except:
                return anomalies
        
        if len(recent_data) < 20:
            return anomalies
        
        # Extract features
        features = self.extract_health_features(recent_data)
        if len(features) == 0:
            return anomalies
        
        # Predict anomaly
        features_scaled = self.scaler.transform([features])
        anomaly_score = self.model.decision_function(features_scaled)[0]
        
        # Convert to anomaly probability
        anomaly_prob = max(0, min(1, (anomaly_score + 0.5) * 2))
        
        if anomaly_prob > 0.7:  # High anomaly probability
            anomalies.append({
                'type': 'system_health',
                'anomaly_score': anomaly_prob,
                'severity': 'high' if anomaly_prob > 0.9 else 'medium',
                'description': f'System health anomaly detected (score: {anomaly_prob:.3f})',
                'recommendation': 'Check system logs and perform health diagnostics'
            })
        
        return anomalies

class ComprehensiveAnomalyDetector:
    """Combines all anomaly detection capabilities"""
    
    def __init__(self):
        self.security_detector = SecurityAnomalyDetector()
        self.performance_detector = PerformanceAnomalyDetector()
        self.health_detector = SystemHealthAnomalyDetector()
        self.anomaly_history = []
    
    def detect_all_anomalies(self, 
                           sensor_data: List[Dict[str, Any]],
                           access_logs: List[Dict[str, Any]] = None,
                           performance_data: List[Dict[str, Any]] = None,
                           bmc_versions: List[Dict[str, Any]] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Detect all types of anomalies"""
        
        all_anomalies = {
            'security': [],
            'performance': [],
            'health': [],
            'total_count': 0
        }
        
        # Security anomalies
        if access_logs:
            all_anomalies['security'].extend(
                self.security_detector.detect_access_anomalies(access_logs)
            )
        
        if bmc_versions:
            all_anomalies['security'].extend(
                self.security_detector.detect_version_mismatches(bmc_versions)
            )
        
        # Performance anomalies
        if performance_data:
            all_anomalies['performance'].extend(
                self.performance_detector.detect_performance_anomalies(performance_data)
            )
        
        # Health anomalies
        if sensor_data:
            all_anomalies['health'].extend(
                self.health_detector.detect_health_anomalies(sensor_data)
            )
        
        # Calculate total count
        all_anomalies['total_count'] = (
            len(all_anomalies['security']) + 
            len(all_anomalies['performance']) + 
            len(all_anomalies['health'])
        )
        
        # Store in history
        if all_anomalies['total_count'] > 0:
            self.anomaly_history.append({
                'timestamp': time.time(),
                'anomalies': all_anomalies.copy()
            })
        
        return all_anomalies
    
    def get_anomaly_trends(self, hours: int = 24) -> Dict[str, Any]:
        """Get anomaly trends over time"""
        cutoff_time = time.time() - (hours * 3600)
        recent_anomalies = [
            entry for entry in self.anomaly_history 
            if entry['timestamp'] > cutoff_time
        ]
        
        if not recent_anomalies:
            return {'trend': 'stable', 'total_anomalies': 0}
        
        # Calculate trend
        anomaly_counts = [entry['anomalies']['total_count'] for entry in recent_anomalies]
        
        if len(anomaly_counts) > 1:
            trend_slope = np.polyfit(range(len(anomaly_counts)), anomaly_counts, 1)[0]
            
            if trend_slope > 0.1:
                trend = 'increasing'
            elif trend_slope < -0.1:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'total_anomalies': sum(anomaly_counts),
            'avg_anomalies_per_hour': np.mean(anomaly_counts) if anomaly_counts else 0,
            'max_anomalies_in_hour': max(anomaly_counts) if anomaly_counts else 0
        } 