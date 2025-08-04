import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from typing import List, Dict, Any, Optional
import joblib
import os
import time
import yaml
from datetime import datetime, timedelta

class MLDrivenRuleGenerator:
    """ML-driven rule generation replacing static YAML rules"""
    
    def __init__(self, model_path: str = "ml/models/rule_generator.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.generated_rules = []
        self.rule_effectiveness = {}
        
    def learn_from_historical_data(self, sensor_data: List[Dict[str, Any]], 
                                 action_history: List[Dict[str, Any]]):
        """Learn optimal rules from historical sensor data and action outcomes"""
        
        # Prepare training data
        training_data = []
        labels = []
        
        for action in action_history:
            if 'triggered_by' in action.get('action', {}):
                trigger = action['action']['triggered_by']
                sensor_name = trigger.get('sensor_name')
                trigger_value = trigger.get('value', 0)
                
                # Find sensor data around the time of action
                action_time = action.get('timestamp', 0)
                relevant_data = [
                    d for d in sensor_data 
                    if d['sensor_name'] == sensor_name and 
                    abs(d['timestamp'] - action_time) < 300  # 5 minutes
                ]
                
                if relevant_data:
                    # Calculate features
                    values = [d['value'] for d in relevant_data]
                    features = [
                        np.mean(values),
                        np.std(values),
                        np.max(values),
                        np.min(values),
                        trigger_value
                    ]
                    
                    training_data.append(features)
                    
                    # Label based on action success
                    success = action.get('result', {}).get('status') == 'success'
                    labels.append(1 if success else 0)
        
        if len(training_data) < 10:
            return False
        
        # Train model
        X = np.array(training_data)
        y = np.array(labels)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_train_scaled, y_train)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump((self.model, self.scaler), self.model_path)
        
        return True
    
    def generate_dynamic_rules(self, sensor_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate dynamic rules based on learned patterns"""
        
        if self.model is None:
            try:
                self.model, self.scaler = joblib.load(self.model_path)
            except:
                return []
        
        rules = []
        
        # Analyze current sensor patterns
        df = pd.DataFrame(sensor_data)
        
        for sensor_name in df['sensor_name'].unique():
            sensor_values = df[df['sensor_name'] == sensor_name]['value'].values
            
            if len(sensor_values) < 10:
                continue
            
            # Calculate statistical features
            mean_val = np.mean(sensor_values)
            std_val = np.std(sensor_values)
            current_val = sensor_values[-1]
            
            # Generate features for prediction
            features = [mean_val, std_val, np.max(sensor_values), np.min(sensor_values), current_val]
            features_scaled = self.scaler.transform([features])
            
            # Predict if action would be successful
            success_prob = self.model.predict_proba(features_scaled)[0][1]
            
            # Generate rules based on patterns
            if current_val > mean_val + 2 * std_val:
                # High value - consider cooling action
                if success_prob > 0.7:
                    rules.append({
                        'name': f'ML_Cooling_{sensor_name}',
                        'when': {
                            'sensor': sensor_name,
                            'condition': '>',
                            'threshold': mean_val + 1.5 * std_val,
                            'confidence': success_prob
                        },
                        'then': {
                            'action': 'SetFanSpeed',
                            'params': {
                                'fan_id': 'Fan1',
                                'rpm': int(1500 + (current_val - mean_val) * 10)
                            }
                        },
                        'ml_generated': True,
                        'success_probability': success_prob
                    })
            
            elif current_val < mean_val - 2 * std_val:
                # Low value - consider heating action
                if success_prob > 0.7:
                    rules.append({
                        'name': f'ML_Heating_{sensor_name}',
                        'when': {
                            'sensor': sensor_name,
                            'condition': '<',
                            'threshold': mean_val - 1.5 * std_val,
                            'confidence': success_prob
                        },
                        'then': {
                            'action': 'SetFanSpeed',
                            'params': {
                                'fan_id': 'Fan1',
                                'rpm': int(1200 - (mean_val - current_val) * 5)
                            }
                        },
                        'ml_generated': True,
                        'success_probability': success_prob
                    })
        
        return rules
    
    def update_rule_effectiveness(self, rule_name: str, action_result: Dict[str, Any]):
        """Update rule effectiveness based on action outcomes"""
        success = action_result.get('status') == 'success'
        
        if rule_name not in self.rule_effectiveness:
            self.rule_effectiveness[rule_name] = {'successes': 0, 'total': 0}
        
        self.rule_effectiveness[rule_name]['total'] += 1
        if success:
            self.rule_effectiveness[rule_name]['successes'] += 1

class MLDrivenActionOptimizer:
    """ML-driven action optimization replacing static action parameters"""
    
    def __init__(self, model_path: str = "ml/models/action_optimizer.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.action_history = []
        
    def learn_optimal_actions(self, sensor_data: List[Dict[str, Any]], 
                            action_history: List[Dict[str, Any]]):
        """Learn optimal action parameters from historical data"""
        
        training_data = []
        labels = []
        
        for action in action_history:
            if 'action' in action and 'result' in action:
                action_type = action['action'].get('action')
                params = action['action'].get('params', {})
                result = action['result']
                
                # Get sensor context
                action_time = action.get('timestamp', 0)
                context_data = [
                    d for d in sensor_data 
                    if abs(d['timestamp'] - action_time) < 300
                ]
                
                if context_data and action_type == 'SetFanSpeed':
                    # Extract features
                    temp_data = [d for d in context_data if d['sensor_name'] == 'CPU_Temperature']
                    fan_data = [d for d in context_data if 'Fan' in d['sensor_name']]
                    
                    if temp_data and fan_data:
                        current_temp = temp_data[-1]['value']
                        current_fan = fan_data[-1]['value']
                        target_rpm = params.get('rpm', 1500)
                        
                        features = [current_temp, current_fan, target_rpm]
                        training_data.append(features)
                        
                        # Label based on temperature improvement
                        temp_before = np.mean([d['value'] for d in temp_data[:-1]]) if len(temp_data) > 1 else current_temp
                        temp_improvement = temp_before - current_temp
                        labels.append(temp_improvement)
        
        if len(training_data) < 10:
            return False
        
        # Train regression model
        X = np.array(training_data)
        y = np.array(labels)
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train_scaled, y_train)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump((self.model, self.scaler), self.model_path)
        
        return True
    
    def optimize_action_parameters(self, action_type: str, current_context: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize action parameters based on current context"""
        
        if self.model is None:
            try:
                self.model, self.scaler = joblib.load(self.model_path)
            except:
                return {}
        
        if action_type == 'SetFanSpeed':
            current_temp = current_context.get('cpu_temperature', 70)
            current_fan = current_context.get('fan_speed', 1500)
            
            # Try different RPM values to find optimal
            best_rpm = current_fan
            best_improvement = 0
            
            for rpm in range(1200, 2200, 100):
                features = [current_temp, current_fan, rpm]
                features_scaled = self.scaler.transform([features])
                
                predicted_improvement = self.model.predict(features_scaled)[0]
                
                if predicted_improvement > best_improvement:
                    best_improvement = predicted_improvement
                    best_rpm = rpm
            
            return {
                'fan_id': 'Fan1',
                'rpm': best_rpm,
                'predicted_improvement': best_improvement,
                'confidence': 0.8  # Placeholder
            }
        
        return {}

class MLDrivenAutomationOrchestrator:
    """Orchestrates ML-driven automation replacing simple rule matching"""
    
    def __init__(self):
        self.rule_generator = MLDrivenRuleGenerator()
        self.action_optimizer = MLDrivenActionOptimizer()
        self.automation_history = []
        
    def generate_and_execute_actions(self, sensor_data: List[Dict[str, Any]], 
                                   action_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate and execute ML-driven actions"""
        
        # Learn from historical data
        self.rule_generator.learn_from_historical_data(sensor_data, action_history)
        self.action_optimizer.learn_optimal_actions(sensor_data, action_history)
        
        # Generate dynamic rules
        dynamic_rules = self.rule_generator.generate_dynamic_rules(sensor_data)
        
        # Execute actions based on rules
        actions = []
        current_context = self._extract_current_context(sensor_data)
        
        for rule in dynamic_rules:
            if self._should_execute_rule(rule, sensor_data):
                # Optimize action parameters
                optimized_params = self.action_optimizer.optimize_action_parameters(
                    rule['then']['action'], current_context
                )
                
                if optimized_params:
                    action = {
                        'name': rule['name'],
                        'action': rule['then']['action'],
                        'params': optimized_params,
                        'triggered_by': {
                            'sensor_name': rule['when']['sensor'],
                            'value': current_context.get(rule['when']['sensor'], 0),
                            'unit': 'N/A'
                        },
                        'ml_generated': True,
                        'confidence': rule['when'].get('confidence', 0.5),
                        'success_probability': rule.get('success_probability', 0.5)
                    }
                    actions.append(action)
        
        return actions
    
    def _extract_current_context(self, sensor_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract current system context from sensor data"""
        context = {}
        
        for record in sensor_data:
            sensor_name = record['sensor_name']
            context[sensor_name] = record['value']
        
        return context
    
    def _should_execute_rule(self, rule: Dict[str, Any], sensor_data: List[Dict[str, Any]]) -> bool:
        """Determine if a rule should be executed based on current conditions"""
        
        sensor_name = rule['when']['sensor']
        condition = rule['when']['condition']
        threshold = rule['when']['threshold']
        
        # Find current value for the sensor
        current_value = None
        for record in sensor_data:
            if record['sensor_name'] == sensor_name:
                current_value = record['value']
                break
        
        if current_value is None:
            return False
        
        # Check condition
        if condition == '>' and current_value > threshold:
            return True
        elif condition == '<' and current_value < threshold:
            return True
        elif condition == '>=' and current_value >= threshold:
            return True
        elif condition == '<=' and current_value <= threshold:
            return True
        
        return False
    
    def update_automation_effectiveness(self, action: Dict[str, Any], outcome: Dict[str, Any]):
        """Update automation effectiveness based on outcomes"""
        
        self.automation_history.append({
            'timestamp': time.time(),
            'action': action,
            'outcome': outcome,
            'success': outcome.get('status') == 'success'
        })
        
        # Update rule effectiveness
        if 'name' in action:
            self.rule_generator.update_rule_effectiveness(action['name'], outcome)
    
    def get_automation_insights(self) -> Dict[str, Any]:
        """Get insights about automation effectiveness"""
        
        if not self.automation_history:
            return {'total_actions': 0, 'success_rate': 0}
        
        total_actions = len(self.automation_history)
        successful_actions = sum(1 for entry in self.automation_history if entry['success'])
        success_rate = successful_actions / total_actions if total_actions > 0 else 0
        
        # Analyze rule effectiveness
        rule_effectiveness = {}
        for rule_name, stats in self.rule_generator.rule_effectiveness.items():
            rule_effectiveness[rule_name] = {
                'success_rate': stats['successes'] / stats['total'] if stats['total'] > 0 else 0,
                'total_executions': stats['total']
            }
        
        return {
            'total_actions': total_actions,
            'success_rate': success_rate,
            'rule_effectiveness': rule_effectiveness,
            'ml_generated_actions': sum(1 for entry in self.automation_history if entry['action'].get('ml_generated', False))
        } 