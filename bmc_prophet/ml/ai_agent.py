import asyncio
import time
from typing import List, Dict, Any, Optional
from .predictors import TemperaturePredictor, FailurePredictor, OptimizationRecommender
from .anomaly_detector import ComprehensiveAnomalyDetector
import numpy as np
import json

class BMCIntelligentAgent:
    """AI agent for intelligent BMC management decisions"""
    
    def __init__(self):
        self.temp_predictor = TemperaturePredictor()
        self.failure_predictor = FailurePredictor()
        self.optimizer = OptimizationRecommender()
        self.anomaly_detector = ComprehensiveAnomalyDetector()
        
        # Decision thresholds
        self.decision_thresholds = {
            'temp_prediction_confidence': 0.7,
            'failure_risk_threshold': 0.6,
            'anomaly_severity_threshold': 0.8,
            'optimization_confidence': 0.6
        }
        
        # Action history for learning
        self.action_history = []
        self.decision_log = []
        
    async def analyze_system_state(self, 
                                 sensor_data: List[Dict[str, Any]],
                                 bmc_name: str) -> Dict[str, Any]:
        """Comprehensive system state analysis"""
        
        analysis = {
            'bmc_name': bmc_name,
            'timestamp': time.time(),
            'temperature_analysis': {},
            'failure_risk': {},
            'anomalies': {},
            'optimization_recommendations': {},
            'overall_health_score': 0,
            'recommended_actions': []
        }
        
        # Temperature analysis and prediction
        if sensor_data:
            temp_data = [d for d in sensor_data if d['sensor_name'] == 'CPU_Temperature']
            if temp_data:
                recent_temps = [d['value'] for d in temp_data[-10:]]  # Last 10 readings
                
                # Predict future temperature
                temp_prediction = self.temp_predictor.predict(recent_temps)
                if temp_prediction:
                    analysis['temperature_analysis'] = {
                        'current_temp': recent_temps[-1],
                        'predicted_temp': temp_prediction[0],
                        'trend': 'increasing' if temp_prediction[0] > recent_temps[-1] else 'decreasing',
                        'confidence': 0.8  # Placeholder confidence
                    }
        
        # Failure risk assessment
        for sensor_name in ['Fan1', 'Fan2']:
            sensor_data_filtered = [d for d in sensor_data if d['sensor_name'] == sensor_name]
            if sensor_data_filtered:
                recent_values = [d['value'] for d in sensor_data_filtered[-10:]]
                risk_score = self.failure_predictor.predict_failure_risk(recent_values)
                analysis['failure_risk'][sensor_name] = {
                    'risk_score': risk_score,
                    'status': 'high_risk' if risk_score > self.decision_thresholds['failure_risk_threshold'] else 'normal'
                }
        
        # Anomaly detection
        anomalies = self.anomaly_detector.detect_all_anomalies(sensor_data)
        analysis['anomalies'] = anomalies
        
        # Optimization recommendations
        if sensor_data:
            thermal_analysis = self.optimizer.analyze_thermal_efficiency(sensor_data)
            analysis['optimization_recommendations'] = thermal_analysis
        
        # Calculate overall health score
        health_score = self._calculate_health_score(analysis)
        analysis['overall_health_score'] = health_score
        
        # Generate recommended actions
        analysis['recommended_actions'] = self._generate_recommended_actions(analysis)
        
        return analysis
    
    def _calculate_health_score(self, analysis: Dict[str, Any]) -> float:
        """Calculate overall system health score (0-100)"""
        score = 100.0
        
        # Temperature impact
        temp_analysis = analysis.get('temperature_analysis', {})
        if temp_analysis:
            current_temp = temp_analysis.get('current_temp', 50)
            if current_temp > 80:
                score -= 30
            elif current_temp > 70:
                score -= 15
            elif current_temp > 60:
                score -= 5
        
        # Failure risk impact
        failure_risks = analysis.get('failure_risk', {})
        for sensor, risk_data in failure_risks.items():
            risk_score = risk_data.get('risk_score', 0)
            if risk_score > 0.8:
                score -= 25
            elif risk_score > 0.6:
                score -= 15
            elif risk_score > 0.4:
                score -= 5
        
        # Anomaly impact
        anomalies = analysis.get('anomalies', {})
        total_anomalies = anomalies.get('total_count', 0)
        score -= total_anomalies * 5
        
        return max(0, min(100, score))
    
    def _generate_recommended_actions(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate recommended actions based on analysis"""
        actions = []
        
        # Temperature-based actions
        temp_analysis = analysis.get('temperature_analysis', {})
        if temp_analysis:
            current_temp = temp_analysis.get('current_temp', 50)
            predicted_temp = temp_analysis.get('predicted_temp', current_temp)
            
            if predicted_temp > 85:
                actions.append({
                    'action': 'SetFanSpeed',
                    'params': {'fan_id': 'Fan1', 'rpm': 2200},
                    'priority': 'critical',
                    'reasoning': f'Predicted temperature {predicted_temp:.1f}°C exceeds critical threshold',
                    'confidence': 0.9
                })
            elif predicted_temp > 75:
                actions.append({
                    'action': 'SetFanSpeed',
                    'params': {'fan_id': 'Fan1', 'rpm': 1800},
                    'priority': 'high',
                    'reasoning': f'Predicted temperature {predicted_temp:.1f}°C requires cooling',
                    'confidence': 0.8
                })
        
        # Failure prevention actions
        failure_risks = analysis.get('failure_risk', {})
        for sensor, risk_data in failure_risks.items():
            risk_score = risk_data.get('risk_score', 0)
            if risk_score > 0.8:
                actions.append({
                    'action': 'PowerCycle',
                    'params': {'delay': 5},
                    'priority': 'critical',
                    'reasoning': f'High failure risk ({risk_score:.2f}) detected for {sensor}',
                    'confidence': 0.85
                })
            elif risk_score > 0.6:
                actions.append({
                    'action': 'SetFanSpeed',
                    'params': {'fan_id': sensor, 'rpm': 1600},
                    'priority': 'medium',
                    'reasoning': f'Moderate failure risk ({risk_score:.2f}) for {sensor}, increasing speed',
                    'confidence': 0.7
                })
        
        # Optimization actions
        optimization = analysis.get('optimization_recommendations', {})
        if 'recommendations' in optimization:
            for rec in optimization['recommendations']:
                if rec.get('type') == 'critical':
                    actions.append({
                        'action': 'SetFanSpeed',
                        'params': {'fan_id': 'Fan1', 'rpm': 2000},
                        'priority': 'high',
                        'reasoning': rec.get('message', 'Optimization recommendation'),
                        'confidence': 0.75
                    })
        
        return actions
    
    async def make_decision(self, 
                          sensor_data: List[Dict[str, Any]],
                          bmc_name: str,
                          current_actions: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make intelligent decision about BMC management"""
        
        # Analyze current system state
        analysis = await self.analyze_system_state(sensor_data, bmc_name)
        
        # Get recommended actions
        recommended_actions = analysis.get('recommended_actions', [])
        
        # Filter actions based on current state and history
        filtered_actions = self._filter_actions(recommended_actions, current_actions)
        
        # Select best action
        selected_action = self._select_best_action(filtered_actions, analysis)
        
        decision = {
            'timestamp': time.time(),
            'bmc_name': bmc_name,
            'analysis': analysis,
            'selected_action': selected_action,
            'reasoning': self._generate_reasoning(selected_action, analysis),
            'confidence': selected_action.get('confidence', 0) if selected_action else 0
        }
        
        # Log decision
        self.decision_log.append(decision)
        
        return decision
    
    def _filter_actions(self, 
                       recommended_actions: List[Dict[str, Any]],
                       current_actions: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Filter actions based on current state and recent history"""
        
        if not current_actions:
            return recommended_actions
        
        # Avoid duplicate actions in short time window
        recent_actions = [a for a in current_actions if time.time() - a.get('timestamp', 0) < 300]  # 5 minutes
        
        filtered = []
        for action in recommended_actions:
            # Check if similar action was recently taken
            is_duplicate = False
            for recent in recent_actions:
                if (action.get('action') == recent.get('action') and 
                    action.get('params') == recent.get('params')):
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                filtered.append(action)
        
        return filtered
    
    def _select_best_action(self, 
                           actions: List[Dict[str, Any]], 
                           analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Select the best action based on priority and confidence"""
        
        if not actions:
            return None
        
        # Sort by priority and confidence
        priority_scores = {'critical': 3, 'high': 2, 'medium': 1, 'low': 0}
        
        scored_actions = []
        for action in actions:
            priority_score = priority_scores.get(action.get('priority', 'low'), 0)
            confidence = action.get('confidence', 0)
            
            # Combined score: priority * 10 + confidence
            combined_score = priority_score * 10 + confidence
            scored_actions.append((combined_score, action))
        
        # Return highest scoring action
        scored_actions.sort(reverse=True)
        return scored_actions[0][1] if scored_actions else None
    
    def _generate_reasoning(self, 
                          action: Optional[Dict[str, Any]], 
                          analysis: Dict[str, Any]) -> str:
        """Generate human-readable reasoning for the decision"""
        
        if not action:
            return "No action required - system operating within normal parameters"
        
        reasoning_parts = []
        
        # Add action-specific reasoning
        if action.get('reasoning'):
            reasoning_parts.append(action['reasoning'])
        
        # Add health score context
        health_score = analysis.get('overall_health_score', 0)
        if health_score < 50:
            reasoning_parts.append(f"System health score is low ({health_score:.1f}/100)")
        elif health_score < 75:
            reasoning_parts.append(f"System health score is moderate ({health_score:.1f}/100)")
        
        # Add anomaly context
        anomalies = analysis.get('anomalies', {})
        total_anomalies = anomalies.get('total_count', 0)
        if total_anomalies > 0:
            reasoning_parts.append(f"Detected {total_anomalies} anomalies requiring attention")
        
        return ". ".join(reasoning_parts) if reasoning_parts else "AI analysis recommended action"
    
    def learn_from_outcome(self, 
                          decision: Dict[str, Any], 
                          outcome: Dict[str, Any]):
        """Learn from action outcomes to improve future decisions"""
        
        learning_entry = {
            'timestamp': time.time(),
            'decision': decision,
            'outcome': outcome,
            'success': outcome.get('status') == 'success',
            'health_improvement': outcome.get('health_improvement', 0)
        }
        
        self.action_history.append(learning_entry)
        
        # Keep only recent history (last 1000 entries)
        if len(self.action_history) > 1000:
            self.action_history = self.action_history[-1000:]
    
    def get_decision_insights(self, hours: int = 24) -> Dict[str, Any]:
        """Get insights about decision-making performance"""
        
        cutoff_time = time.time() - (hours * 3600)
        recent_decisions = [
            entry for entry in self.decision_log 
            if entry['timestamp'] > cutoff_time
        ]
        
        if not recent_decisions:
            return {'total_decisions': 0, 'success_rate': 0}
        
        # Calculate success rate
        successful_decisions = [
            d for d in recent_decisions 
            if d.get('confidence', 0) > 0.7
        ]
        
        success_rate = len(successful_decisions) / len(recent_decisions) if recent_decisions else 0
        
        # Calculate average confidence
        avg_confidence = np.mean([d.get('confidence', 0) for d in recent_decisions])
        
        return {
            'total_decisions': len(recent_decisions),
            'success_rate': success_rate,
            'avg_confidence': avg_confidence,
            'decision_types': self._analyze_decision_types(recent_decisions)
        }
    
    def _analyze_decision_types(self, decisions: List[Dict[str, Any]]) -> Dict[str, int]:
        """Analyze types of decisions made"""
        decision_types = {}
        
        for decision in decisions:
            action = decision.get('selected_action', {})
            action_type = action.get('action', 'unknown')
            decision_types[action_type] = decision_types.get(action_type, 0) + 1
        
        return decision_types 