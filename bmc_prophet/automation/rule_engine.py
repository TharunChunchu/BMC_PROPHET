import yaml
from typing import List, Dict, Any
import os

class Action:
    def __init__(self, name: str, action: str, params: Dict[str, Any], triggered_by: Dict[str, Any]):
        self.name = name
        self.action = action
        self.params = params
        self.triggered_by = triggered_by

    def to_dict(self):
        return {
            'name': self.name,
            'action': self.action,
            'params': self.params,
            'triggered_by': self.triggered_by
        }

def load_rules(config_path: str = None) -> List[Dict[str, Any]]:
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '../config/actions.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def match_rules(batch: List[Dict[str, Any]], rules: List[Dict[str, Any]]) -> List[Action]:
    actions = []
    for rule in rules:
        for record in batch:
            if record['sensor_name'] == rule['when']['sensor']:
                cond = rule['when']['condition']
                threshold = rule['when']['threshold']
                value = record['value']
                if cond == '>' and value > threshold:
                    actions.append(Action(
                        name=rule['name'],
                        action=rule['then']['action'],
                        params=rule['then'].get('params', {}),
                        triggered_by=record
                    ))
                if cond == '<' and value < threshold:
                    actions.append(Action(
                        name=rule['name'],
                        action=rule['then']['action'],
                        params=rule['then'].get('params', {}),
                        triggered_by=record
                    ))
    return actions
