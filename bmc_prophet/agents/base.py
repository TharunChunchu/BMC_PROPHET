from typing import List, Any
from automation.rule_engine import Action

class Agent:
    def evaluate(self, batch: List[dict]) -> List[Action]:
        raise NotImplementedError
