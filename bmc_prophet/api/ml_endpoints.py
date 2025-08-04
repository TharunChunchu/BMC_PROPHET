from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
import time
import asyncio
from ml import (
    TemperaturePredictor, 
    FailurePredictor, 
    OptimizationRecommender,
    ComprehensiveAnomalyDetector,
    BMCIntelligentAgent
)
from storage.timeseries import TimeSeriesStorage

router = APIRouter()
storage = TimeSeriesStorage()

# Initialize ML components
temp_predictor = TemperaturePredictor()
failure_predictor = FailurePredictor()
optimizer = OptimizationRecommender()
anomaly_detector = ComprehensiveAnomalyDetector()
ai_agent = BMCIntelligentAgent()

@router.post("/api/v1/ml/train/temperature")
async def train_temperature_predictor(bmc_name: str, sensor_name: str = "CPU_Temperature"):
    """Train the temperature prediction model"""
    try:
        # Get historical data
        historical_data = storage.get_batch(bmc_name, int(time.time()) - (24 * 3600))  # Last 24 hours
        
        if len(historical_data) < 50:
            raise HTTPException(status_code=400, detail="Insufficient data for training (need at least 50 records)")
        
        # Train model
        success = temp_predictor.train(historical_data, sensor_name)
        
        if success:
            return {
                "status": "success",
                "message": f"Temperature predictor trained successfully for {sensor_name}",
                "data_points": len(historical_data),
                "model_path": temp_predictor.model_path
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to train temperature predictor")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@router.post("/api/v1/ml/train/failure")
async def train_failure_predictor(bmc_name: str, sensor_name: str = "Fan1"):
    """Train the failure prediction model"""
    try:
        # Get historical data
        historical_data = storage.get_batch(bmc_name, int(time.time()) - (24 * 3600))  # Last 24 hours
        
        if len(historical_data) < 50:
            raise HTTPException(status_code=400, detail="Insufficient data for training (need at least 50 records)")
        
        # Train model
        success = failure_predictor.train(historical_data, sensor_name)
        
        if success:
            return {
                "status": "success",
                "message": f"Failure predictor trained successfully for {sensor_name}",
                "data_points": len(historical_data),
                "model_path": failure_predictor.model_path
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to train failure predictor")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@router.post("/api/v1/ml/train/anomaly")
async def train_anomaly_detector(bmc_name: str):
    """Train the anomaly detection model"""
    try:
        # Get historical data
        historical_data = storage.get_batch(bmc_name, int(time.time()) - (24 * 3600))  # Last 24 hours
        
        if len(historical_data) < 100:
            raise HTTPException(status_code=400, detail="Insufficient data for training (need at least 100 records)")
        
        # Train model
        success = anomaly_detector.health_detector.train(historical_data)
        
        if success:
            return {
                "status": "success",
                "message": "Anomaly detector trained successfully",
                "data_points": len(historical_data),
                "model_path": anomaly_detector.health_detector.model_path
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to train anomaly detector")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")

@router.get("/api/v1/ml/predict/temperature/{bmc_name}")
async def predict_temperature(bmc_name: str, sensor_name: str = "CPU_Temperature", include_analysis: bool = False):
    """Predict future temperature values"""
    try:
        # Get recent data
        recent_data = storage.get_batch(bmc_name, int(time.time()) - (3600))  # Last hour
        
        if len(recent_data) < 10:
            raise HTTPException(status_code=400, detail="Insufficient data for prediction (need at least 10 records)")
        
        # Filter by sensor
        sensor_data = [d for d in recent_data if d['sensor_name'] == sensor_name]
        if len(sensor_data) < 10:
            raise HTTPException(status_code=400, detail=f"Insufficient {sensor_name} data for prediction")
        
        # Get recent values
        recent_values = [d['value'] for d in sensor_data[-10:]]
        
        # Make prediction
        predictions = temp_predictor.predict(recent_values)
        
        if predictions:
            response = {
                "status": "success",
                "bmc_name": bmc_name,
                "sensor_name": sensor_name,
                "current_value": recent_values[-1],
                "predicted_value": predictions[0],
                "trend": "increasing" if predictions[0] > recent_values[-1] else "decreasing",
                "confidence": 0.8,  # Placeholder
                "timestamp": int(time.time())
            }
            
            if include_analysis:
                # Add threshold analysis
                current_threshold = 85  # Default threshold
                recommended_threshold = 80
                threshold_status = "normal" if recent_values[-1] < current_threshold else "warning"
                threshold_recommendation = "Temperature is within normal range" if threshold_status == "normal" else "Consider increasing cooling"
                
                response["threshold_analysis"] = {
                    "current_threshold": current_threshold,
                    "recommended_threshold": recommended_threshold,
                    "threshold_status": threshold_status,
                    "threshold_recommendation": threshold_recommendation
                }
                
                # Add historical trends
                avg_value = sum(recent_values) / len(recent_values)
                trend_direction = "increasing" if recent_values[-1] > avg_value else "decreasing"
                volatility = sum(abs(x - avg_value) for x in recent_values) / len(recent_values)
                seasonal_pattern = "stable"
                
                response["historical_trends"] = {
                    "avg_value": avg_value,
                    "trend_direction": trend_direction,
                    "volatility": volatility,
                    "seasonal_pattern": seasonal_pattern
                }
                
                # Add action recommendations
                response["action_recommendations"] = [
                    {
                        "action": "Increase Fan Speed",
                        "priority": "medium" if recent_values[-1] > 70 else "low",
                        "description": "Increase cooling fan speed to reduce temperature",
                        "expected_impact": "Reduce temperature by 5-10°C"
                    },
                    {
                        "action": "Check Airflow",
                        "priority": "high" if recent_values[-1] > 80 else "medium",
                        "description": "Verify proper airflow and ventilation",
                        "expected_impact": "Improve thermal efficiency"
                    }
                ]
            
            return response
        else:
            raise HTTPException(status_code=500, detail="Failed to generate prediction")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.get("/api/v1/ml/predict/failure/{bmc_name}")
async def predict_failure_risk(bmc_name: str, sensor_name: str = "Fan1", include_analysis: bool = False):
    """Predict failure risk for a component"""
    try:
        # Get recent data
        recent_data = storage.get_batch(bmc_name, int(time.time()) - (3600))  # Last hour
        
        if len(recent_data) < 10:
            raise HTTPException(status_code=400, detail="Insufficient data for prediction (need at least 10 records)")
        
        # Filter by sensor
        sensor_data = [d for d in recent_data if d['sensor_name'] == sensor_name]
        if len(sensor_data) < 10:
            raise HTTPException(status_code=400, detail=f"Insufficient {sensor_name} data for prediction")
        
        # Get recent values
        recent_values = [d['value'] for d in sensor_data[-10:]]
        
        # Predict failure risk
        risk_score = failure_predictor.predict_failure_risk(recent_values)
        
        response = {
            "status": "success",
            "bmc_name": bmc_name,
            "sensor_name": sensor_name,
            "current_value": recent_values[-1],
            "risk_score": risk_score,
            "risk_level": "high" if risk_score > 0.6 else "medium" if risk_score > 0.3 else "low",
            "recommendation": "Immediate attention required" if risk_score > 0.8 else "Monitor closely" if risk_score > 0.6 else "Normal operation",
            "timestamp": int(time.time())
        }
        
        if include_analysis:
            # Add action recommendations based on risk level
            recommendations = []
            
            if risk_score > 0.8:
                recommendations.extend([
                    {
                        "action": "Immediate Maintenance",
                        "priority": "high",
                        "description": "Schedule immediate maintenance to prevent failure",
                        "expected_impact": "Prevent component failure"
                    },
                    {
                        "action": "Replace Component",
                        "priority": "high",
                        "description": "Consider replacing the component",
                        "expected_impact": "Ensure system reliability"
                    }
                ])
            elif risk_score > 0.6:
                recommendations.extend([
                    {
                        "action": "Schedule Maintenance",
                        "priority": "medium",
                        "description": "Schedule maintenance within the next week",
                        "expected_impact": "Reduce failure risk"
                    },
                    {
                        "action": "Monitor Performance",
                        "priority": "medium",
                        "description": "Increase monitoring frequency",
                        "expected_impact": "Early failure detection"
                    }
                ])
            else:
                recommendations.extend([
                    {
                        "action": "Regular Check",
                        "priority": "low",
                        "description": "Continue regular maintenance schedule",
                        "expected_impact": "Maintain optimal performance"
                    }
                ])
            
            response["action_recommendations"] = recommendations
        
        return response
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.get("/api/v1/ml/optimize/thermal/{bmc_name}")
async def optimize_thermal_efficiency(bmc_name: str):
    """Analyze and optimize thermal efficiency"""
    try:
        # Get recent data
        recent_data = storage.get_batch(bmc_name, int(time.time()) - (3600))  # Last hour
        
        if len(recent_data) < 20:
            raise HTTPException(status_code=400, detail="Insufficient data for optimization analysis")
        
        # Analyze thermal efficiency
        analysis = optimizer.analyze_thermal_efficiency(recent_data)
        
        if 'error' in analysis:
            raise HTTPException(status_code=400, detail=analysis['error'])
        
        return {
            "status": "success",
            "bmc_name": bmc_name,
            "analysis": analysis,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization analysis failed: {str(e)}")

@router.get("/api/v1/ml/anomalies/{bmc_name}")
async def detect_anomalies(bmc_name: str):
    """Detect all types of anomalies"""
    try:
        # Get recent data
        recent_data = storage.get_batch(bmc_name, int(time.time()) - (3600))  # Last hour
        
        if len(recent_data) < 20:
            raise HTTPException(status_code=400, detail="Insufficient data for anomaly detection")
        
        # Detect anomalies
        anomalies = anomaly_detector.detect_all_anomalies(recent_data)
        
        return {
            "status": "success",
            "bmc_name": bmc_name,
            "anomalies": anomalies,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")

@router.post("/api/v1/ml/ai/decision/{bmc_name}")
async def make_ai_decision(bmc_name: str):
    """Make AI-driven decision for BMC management"""
    try:
        # Get recent data
        recent_data = storage.get_batch(bmc_name, int(time.time()) - (3600))  # Last hour
        
        if len(recent_data) < 20:
            raise HTTPException(status_code=400, detail="Insufficient data for AI decision making")
        
        # Make AI decision
        decision = await ai_agent.make_decision(recent_data, bmc_name)
        
        return {
            "status": "success",
            "decision": decision,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI decision failed: {str(e)}")

@router.get("/api/v1/ml/ai/insights")
async def get_ai_insights(hours: int = 24):
    """Get insights about AI decision-making performance"""
    try:
        insights = ai_agent.get_decision_insights(hours)
        
        return {
            "status": "success",
            "insights": insights,
            "time_window_hours": hours,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get AI insights: {str(e)}")

@router.get("/api/v1/ml/anomaly/trends")
async def get_anomaly_trends(hours: int = 24):
    """Get anomaly trends over time"""
    try:
        trends = anomaly_detector.get_anomaly_trends(hours)
        
        return {
            "status": "success",
            "trends": trends,
            "time_window_hours": hours,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get anomaly trends: {str(e)}")

@router.post("/api/v1/ml/optimize/fan-settings/{bmc_name}")
async def recommend_fan_settings(bmc_name: str, current_temp: float, target_temp: float = 65):
    """Recommend optimal fan settings based on temperature"""
    try:
        recommendations = optimizer.recommend_fan_settings(current_temp, target_temp)
        
        return {
            "status": "success",
            "bmc_name": bmc_name,
            "current_temperature": current_temp,
            "target_temperature": target_temp,
            "recommendations": recommendations,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fan optimization failed: {str(e)}")

@router.get("/api/v1/ml/models/status")
async def get_model_status():
    """Get status of all ML models"""
    try:
        import os
        
        model_status = {
            "temperature_predictor": {
                "path": temp_predictor.model_path,
                "exists": os.path.exists(temp_predictor.model_path),
                "trained": temp_predictor.model is not None
            },
            "failure_predictor": {
                "path": failure_predictor.model_path,
                "exists": os.path.exists(failure_predictor.model_path),
                "trained": failure_predictor.model is not None
            },
            "anomaly_detector": {
                "path": anomaly_detector.health_detector.model_path,
                "exists": os.path.exists(anomaly_detector.health_detector.model_path),
                "trained": anomaly_detector.health_detector.model is not None
            }
        }
        
        return {
            "status": "success",
            "models": model_status,
            "timestamp": int(time.time())
        }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model status: {str(e)}") 