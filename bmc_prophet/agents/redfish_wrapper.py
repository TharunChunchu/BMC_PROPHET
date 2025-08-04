import httpx
from typing import Dict, Any
import asyncio

class RedfishWrapper:
    def __init__(self, uri: str, username: str, password: str):
        self.uri = uri
        self.username = username
        self.password = password
        self._state_cache: Dict[str, Any] = {}

    async def get_system_state(self) -> Dict[str, Any]:
        # For demo, just get /redfish/v1/Chassis/1/Thermal
        async with httpx.AsyncClient(verify=False, timeout=10) as client:
            resp = await client.get(f"{self.uri}/redfish/v1/Chassis/1/Thermal", auth=(self.username, self.password))
            if resp.status_code == 200:
                data = resp.json()
                self._state_cache = data
                return data
            return {}

    async def perform_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        # Example: SetFanSpeed or PowerCycle
        if action == "SetFanSpeed":
            # Use the correct endpoint for setting fan speed
            endpoint = f"{self.uri}/redfish/v1/Chassis/1/Thermal/Actions/Thermal.SetFanSpeed"
            payload = {
                "FanId": params.get("fan_id", "Fan1"),
                "rpm": params.get("rpm", 1500)
            }
            async with httpx.AsyncClient(verify=False, timeout=10) as client:
                resp = await client.post(endpoint, json=payload, auth=(self.username, self.password))
                if resp.status_code == 200:
                    return {"status": "success", "response": resp.json()}
                return {"status": resp.status_code, "response": resp.text}
        elif action == "PowerCycle":
            endpoint = f"{self.uri}/redfish/v1/Systems/1/Actions/ComputerSystem.Reset"
            payload = {"ResetType": "PowerCycle"}
            async with httpx.AsyncClient(verify=False, timeout=10) as client:
                resp = await client.post(endpoint, json=payload, auth=(self.username, self.password))
                if resp.status_code == 200:
                    return {"status": "success", "response": resp.json()}
                return {"status": resp.status_code, "response": resp.text}
        elif action == "Reboot":
            endpoint = f"{self.uri}/redfish/v1/Systems/1/Actions/ComputerSystem.Reset"
            payload = {"ResetType": "GracefulRestart"}
            async with httpx.AsyncClient(verify=False, timeout=10) as client:
                resp = await client.post(endpoint, json=payload, auth=(self.username, self.password))
                if resp.status_code == 200:
                    return {"status": "success", "response": resp.json()}
                return {"status": resp.status_code, "response": resp.text}
        return {"status": "unknown_action", "action": action}
