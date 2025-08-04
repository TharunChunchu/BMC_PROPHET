import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from typing import List, Dict, Any, Optional, Tuple
import joblib
import os
import time
from datetime import datetime, timedelta

class TemperaturePredictor:
    """Predicts future temperature values based on historical data"""
    
    def __init__(self, model_path: str = "ml/models/temperature_predictor.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.feature_window = 10  # Use last 10 readings to predict next
        self.prediction_horizon = 5  # Predict 5 steps ahead
        
    def prepare_features(self, data: List[Dict[str, Any]], sensor_name: str) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare features from time series data"""
        df = pd.DataFrame(data)
        sensor_data = df[df['sensor_name'] == sensor_name].sort_values('timestamp')
        
        if len(sensor_data) < self.feature_window + 1:
            return np.array([]), np.array([])
        
        features = []
        targets = []
        
        for i in range(len(sensor_data) - self.feature_window):
            # Create feature vector from window
            window = sensor_data.iloc[i:i+self.feature_window]['value'].values
            target = sensor_data.iloc[i+self.feature_window]['value']
            
            features.append(window)
            targets.append(target)
        
        return np.array(features), np.array(targets)
    
    def train(self, data: List[Dict[str, Any]], sensor_name: str = "CPU_Temperature"):
        """Train the temperature prediction model"""
        X, y = self.prepare_features(data, sensor_name)
        
        if len(X) == 0:
            print(f"Insufficient data for training {sensor_name} predictor")
            return False
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        
        print(f"Temperature predictor trained - Train R²: {train_score:.3f}, Test R²: {test_score:.3f}")
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump((self.model, self.scaler), self.model_path)
        
        return True
    
    def predict(self, recent_data: List[float]) -> List[float]:
        """Predict future temperature values"""
        if self.model is None:
            # Try to load model
            try:
                self.model, self.scaler = joblib.load(self.model_path)
            except:
                return []
        
        if len(recent_data) < self.feature_window:
            return []
        
        # Prepare input
        features = np.array(recent_data[-self.feature_window:]).reshape(1, -1)
        features_scaled = self.scaler.transform(features)
        
        # Make prediction
        prediction = self.model.predict(features_scaled)[0]
        
        return [prediction]

class FailurePredictor:
    """Predicts component failures using anomaly detection"""
    
    def __init__(self, model_path: str = "ml/models/failure_predictor.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.anomaly_threshold = 0.1
        
    def prepare_features(self, data: List[Dict[str, Any]], sensor_name: str) -> np.ndarray:
        """Prepare features for failure prediction"""
        df = pd.DataFrame(data)
        sensor_data = df[df['sensor_name'] == sensor_name].sort_values('timestamp')
        
        if len(sensor_data) < 20:
            return np.array([])
        
        # Calculate statistical features
        features = []
        window_size = 10
        
        for i in range(window_size, len(sensor_data)):
            window = sensor_data.iloc[i-window_size:i]['value'].values
            
            feature_vector = [
                np.mean(window),      # Mean
                np.std(window),       # Standard deviation
                np.max(window),       # Maximum
                np.min(window),       # Minimum
                np.ptp(window),       # Peak-to-peak
                np.percentile(window, 25),  # Q1
                np.percentile(window, 75),  # Q3
                np.median(window),    # Median
                len(window[window > np.mean(window)]),  # Above mean count
                np.gradient(window).mean()  # Rate of change
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def train(self, data: List[Dict[str, Any]], sensor_name: str = "Fan1"):
        """Train the failure prediction model"""
        X = self.prepare_features(data, sensor_name)
        
        if len(X) == 0:
            print(f"Insufficient data for training {sensor_name} failure predictor")
            return False
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train isolation forest for anomaly detection
        self.model = IsolationForest(contamination=self.anomaly_threshold, random_state=42)
        self.model.fit(X_scaled)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump((self.model, self.scaler), self.model_path)
        
        print(f"Failure predictor trained for {sensor_name}")
        return True
    
    def predict_failure_risk(self, recent_data: List[float]) -> float:
        """Predict failure risk (0-1, higher = more likely to fail)"""
        if self.model is None:
            try:
                self.model, self.scaler = joblib.load(self.model_path)
            except:
                return 0.0
        
        if len(recent_data) < 10:
            return 0.0
        
        # Calculate features for recent window
        window = recent_data[-10:]
        feature_vector = [
            np.mean(window),
            np.std(window),
            np.max(window),
            np.min(window),
            np.ptp(window),
            np.percentile(window, 25),
            np.percentile(window, 75),
            np.median(window),
            len([x for x in window if x > np.mean(window)]),
            np.gradient(window).mean()
        ]
        
        # Predict anomaly score
        features_scaled = self.scaler.transform([feature_vector])
        anomaly_score = self.model.decision_function(features_scaled)[0]
        
        # Convert to risk score (0-1)
        risk_score = max(0, min(1, (anomaly_score + 0.5) * 2))
        
        return risk_score

class OptimizationRecommender:
    """Recommends optimal settings for BMC components"""
    
    def __init__(self):
        self.thermal_models = {}
        self.power_models = {}
        
    def analyze_thermal_efficiency(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze thermal efficiency and recommend optimizations"""
        df = pd.DataFrame(data)
        
        # Get temperature and fan data
        temp_data = df[df['sensor_name'] == 'CPU_Temperature']
        fan_data = df[df['sensor_name'].isin(['Fan1', 'Fan2'])]
        
        if len(temp_data) == 0 or len(fan_data) == 0:
            return {"error": "Insufficient thermal data"}
        
        # Calculate thermal efficiency metrics
        avg_temp = temp_data['value'].mean()
        temp_variance = temp_data['value'].var()
        avg_fan_speed = fan_data['value'].mean()
        
        # Analyze temperature-fan correlation
        if len(temp_data) > 10 and len(fan_data) > 10:
            # Simple correlation analysis
            temp_values = temp_data['value'].values[:len(fan_data)]
            fan_values = fan_data['value'].values[:len(temp_values)]
            
            if len(temp_values) == len(fan_values):
                correlation = np.corrcoef(temp_values, fan_values)[0, 1]
            else:
                correlation = 0
        else:
            correlation = 0
        
        # Generate recommendations
        recommendations = []
        
        if avg_temp > 75:
            recommendations.append({
                "type": "critical",
                "message": "High average temperature detected",
                "action": "Increase fan speeds or check thermal paste"
            })
        
        if temp_variance > 100:
            recommendations.append({
                "type": "warning",
                "message": "High temperature variance detected",
                "action": "Check for thermal throttling or uneven cooling"
            })
        
        if correlation < 0.3:
            recommendations.append({
                "type": "info",
                "message": "Poor temperature-fan correlation",
                "action": "Optimize fan control algorithm"
            })
        
        if avg_fan_speed > 2000:
            recommendations.append({
                "type": "warning",
                "message": "High average fan speeds",
                "action": "Consider thermal optimization to reduce noise"
            })
        
        return {
            "metrics": {
                "avg_temperature": avg_temp,
                "temp_variance": temp_variance,
                "avg_fan_speed": avg_fan_speed,
                "temp_fan_correlation": correlation
            },
            "recommendations": recommendations,
            "efficiency_score": max(0, min(100, 100 - (avg_temp - 50) * 2))
        }
    
    def recommend_fan_settings(self, current_temp: float, target_temp: float = 65) -> Dict[str, Any]:
        """Recommend optimal fan settings based on temperature"""
        temp_diff = current_temp - target_temp
        
        if temp_diff <= 0:
            # Temperature is good, use minimal cooling
            return {
                "fan1_rpm": 1200,
                "fan2_rpm": 1200,
                "reasoning": "Temperature within optimal range"
            }
        elif temp_diff <= 10:
            # Slightly warm, moderate cooling
            return {
                "fan1_rpm": 1500,
                "fan2_rpm": 1400,
                "reasoning": "Moderate cooling for slight temperature increase"
            }
        elif temp_diff <= 20:
            # Warm, increased cooling
            return {
                "fan1_rpm": 1800,
                "fan2_rpm": 1700,
                "reasoning": "Increased cooling for elevated temperature"
            }
        else:
            # Hot, maximum cooling
            return {
                "fan1_rpm": 2200,
                "fan2_rpm": 2100,
                "reasoning": "Maximum cooling for high temperature"
            }
    
    def predict_optimal_power_settings(self, workload_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Predict optimal power settings based on workload patterns"""
        # This would analyze CPU usage, memory usage, etc.
        # For now, return basic recommendations
        return {
            "power_mode": "balanced",
            "cpu_frequency": "auto",
            "memory_frequency": "auto",
            "reasoning": "Balanced power mode for optimal performance/efficiency"
        } 