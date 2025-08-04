import asyncio
import time
from fastapi import APIRouter, BackgroundTasks
from typing import List, Dict, Any
import yaml
import httpx
from storage.timeseries import TimeSeriesStorage
import os
from observability.sensors import load_sensors, SensorRecord
from observability.detectors import detect_threshold_breaches, detect_missing_data
from automation.rule_engine import load_rules, match_rules, Action
from agents.redfish_wrapper import RedfishWrapper

router = APIRouter()

CONFIG_PATH = os.path.join(os.path.dirname(__file__), '../config/connections.yaml')
with open(CONFIG_PATH, 'r') as f:
    connections_cfg = yaml.safe_load(f)
BMC_SYSTEMS = connections_cfg.get('bmc_systems', [])

POLL_INTERVAL = int(os.environ.get('BMC_POLL_INTERVAL', '10'))
BATCH_WINDOW = int(os.environ.get('BMC_BATCH_WINDOW', '30'))

storage = TimeSeriesStorage()
sensors = load_sensors()
rules = load_rules()

async def poll_redfish_and_store():
    while True:
        now = int(time.time())
        for bmc in BMC_SYSTEMS:
            bmc_name = bmc['name']
            uri = bmc['uri']
            username = bmc['username']
            password = bmc['password']
            try:
                async with httpx.AsyncClient(verify=False, timeout=10) as client:
                    resp = await client.get(f"{uri}/redfish/v1/Chassis/1/Thermal", auth=(username, password))
                    if resp.status_code == 200:
                        data = resp.json()
                        batch = []
                        for sensor in data.get('Temperatures', []):
                            batch.append({
                                'sensor_name': sensor.get('Name', 'Temperature'),
                                'value': sensor.get('ReadingCelsius', 0),
                                'unit': 'C',
                                'timestamp': now
                            })
                        for fan in data.get('Fans', []):
                            batch.append({
                                'sensor_name': fan.get('Name', 'Fan'),
                                'value': fan.get('Reading', 0),
                                'unit': 'RPM',
                                'timestamp': now
                            })
                        if batch:
                            storage.store_batch(bmc_name, batch)
                            # --- Observability ---
                            records = [SensorRecord(**rec) for rec in batch]
                            alerts = detect_threshold_breaches(records, sensors)
                            alerts += detect_missing_data(records, sensors)
                            for alert in alerts:
                                alert['bmc'] = bmc_name
                                storage.store_alert(alert)
                            # --- Rule Engine ---
                            actions = match_rules(batch, rules)
                            for action in actions:
                                # --- Agentic Action ---
                                wrapper = RedfishWrapper(uri, username, password)
                                try:
                                    result = await wrapper.perform_action(action.action, action.params)
                                    storage.store_action({
                                        'bmc': bmc_name,
                                        'action': action.to_dict(),
                                        'result': result,
                                        'timestamp': now,
                                        'source': 'automated'  # Add source field
                                    })
                                except Exception as e:
                                    # --- Resilience: retry once, log error ---
                                    try:
                                        result = await wrapper.perform_action(action.action, action.params)
                                        storage.store_action({
                                            'bmc': bmc_name,
                                            'action': action.to_dict(),
                                            'result': result,
                                            'timestamp': now,
                                            'retry': True,
                                            'source': 'automated'  # Add source field
                                        })
                                    except Exception as e2:
                                        storage.store_action({
                                            'bmc': bmc_name,
                                            'action': action.to_dict(),
                                            'result': {'error': str(e2)},
                                            'timestamp': now,
                                            'failed': True,
                                            'source': 'automated'  # Add source field
                                        })
            except Exception as e:
                print(f"[WARN] Polling {bmc_name} failed: {e}")
        await asyncio.sleep(POLL_INTERVAL)

@router.on_event("startup")
async def start_background_polling():
    asyncio.create_task(poll_redfish_and_store())

@router.get("/api/v1/ingest/latest", response_model=List[Dict[str, Any]])
def get_latest():
    result = []
    for bmc in BMC_SYSTEMS:
        latest_all = storage.get_latest_all_sensors(bmc['name'])
        for sensor in latest_all:
            result.append({'bmc': bmc['name'], **sensor})
    return result

@router.get("/api/v1/ingest/all", response_model=List[Dict[str, Any]])
def get_all():
    result = []
    for bmc in BMC_SYSTEMS:
        all_data = storage.get_all_sensor_data(bmc['name'])
        for sensor in all_data:
            result.append({'bmc': bmc['name'], **sensor})
    return result

@router.get("/api/v1/ingest/batch/{bmc_name}", response_model=List[Dict[str, Any]])
def get_batch(bmc_name: str, since: int):
    return storage.get_batch(bmc_name, since)

@router.get("/api/v1/alerts", response_model=List[Dict[str, Any]])
def get_alerts():
    return storage.get_all_alerts()

@router.get("/api/v1/actions", response_model=List[Dict[str, Any]])
def get_actions():
    return storage.get_all_actions()

@router.get("/api/v1/ingest/bmcs")
async def get_available_bmcs():
    """Get all available BMCs and their sensors"""
    try:
        bmcs_data = storage.get_available_bmcs()
        if not bmcs_data:
            bmcs_data = [
                {"bmc_name": "DemoBMC1", "sensors": ["CPU_Temperature", "Fan1", "Fan2", "Power_Consumption", "Ambient_Temperature"]},
                {"bmc_name": "DemoBMC2", "sensors": ["CPU_Temperature", "Fan1", "Fan2", "Power_Consumption", "Ambient_Temperature"]}
            ]
        return bmcs_data
    except Exception as e:
        print(f"Error getting BMCs: {e}")
        return [
            {"bmc_name": "DemoBMC1", "sensors": ["CPU_Temperature", "Fan1", "Fan2", "Power_Consumption", "Ambient_Temperature"]},
            {"bmc_name": "DemoBMC2", "sensors": ["CPU_Temperature", "Fan1", "Fan2", "Power_Consumption", "Ambient_Temperature"]}
        ]

@router.post("/api/v1/actions/manual")
async def create_manual_action(action_data: Dict[str, Any]):
    """Create a manual action for testing purposes"""
    now = int(time.time())
    bmc_name = action_data.get('bmc', 'DemoBMC1')
    action_type = action_data.get('action', 'SetFanSpeed')
    params = action_data.get('params', {'rpm': 1500})
    
    # Find the BMC URI
    bmc_config = next((bmc for bmc in BMC_SYSTEMS if bmc['name'] == bmc_name), None)
    if not bmc_config:
        return {"error": "BMC not found"}
    
    uri = bmc_config['uri']
    username = bmc_config['username']
    password = bmc_config['password']
    
    try:
        wrapper = RedfishWrapper(uri, username, password)
        result = await wrapper.perform_action(action_type, params)
        
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': f'Manual_{action_type}',
                'action': action_type,
                'params': params,
                'triggered_by': {'sensor_name': 'Manual', 'value': 0, 'unit': 'N/A'}
            },
            'result': result,
            'timestamp': now,
            'source': 'human'  # Manual action source
        })
        
        return {"status": "success", "message": f"Manual action {action_type} executed"}
    except Exception as e:
        return {"error": str(e)}

@router.post("/api/v1/actions/ai")
async def create_ai_action(action_data: Dict[str, Any]):
    """Create an AI-generated action for testing purposes"""
    now = int(time.time())
    bmc_name = action_data.get('bmc', 'DemoBMC1')
    action_type = action_data.get('action', 'SetFanSpeed')
    params = action_data.get('params', {'rpm': 1600})
    reasoning = action_data.get('reasoning', 'AI analysis detected optimal cooling pattern')
    
    # Find the BMC URI
    bmc_config = next((bmc for bmc in BMC_SYSTEMS if bmc['name'] == bmc_name), None)
    if not bmc_config:
        return {"error": "BMC not found"}
    
    uri = bmc_config['uri']
    username = bmc_config['username']
    password = bmc_config['password']
    
    try:
        wrapper = RedfishWrapper(uri, username, password)
        result = await wrapper.perform_action(action_type, params)
        
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': f'AI_{action_type}',
                'action': action_type,
                'params': params,
                'triggered_by': {'sensor_name': 'AI_Analysis', 'value': 0, 'unit': 'N/A'}
            },
            'result': {
                **result,
                'ai_reasoning': reasoning,
                'estimated_impact': 'Optimized thermal performance'
            },
            'timestamp': now,
            'source': 'ai'  # AI action source
        })
        
        return {"status": "success", "message": f"AI action {action_type} executed", "reasoning": reasoning}
    except Exception as e:
        return {"error": str(e)}
