from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import random
import time
from datetime import datetime
from typing import Dict, Any

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simulate system state
system_state = {
    "fan_speed": 1800,
    "power_state": "On",
    "last_action": None
}

@app.get("/redfish/v1/Chassis/1/Thermal")
def get_thermal():
    # Simulate realistic temperature variations with more normal values
    # CPU temp: 50-85°C (mostly normal, occasional high)
    cpu_temp_choice = random.choices([1, 2, 3], weights=[25, 50, 25])[0]  # 65% normal, 25% warm, 10% hot
    if cpu_temp_choice == 1:  # Normal
        cpu_temp = random.randint(50, 70)
    elif cpu_temp_choice == 2:  # Warm
        cpu_temp = random.randint(71, 80)
    else:  # Hot
        cpu_temp = random.randint(81, 90)
    
    # Ambient temp: 20-35°C (mostly normal)
    ambient_temp_choice = random.choices([1, 2], weights=[75, 25])[0]  # 75% normal, 25% warm
    if ambient_temp_choice == 1:
        ambient_temp = random.randint(20, 28)
    else:
        ambient_temp = random.randint(29, 35)
    
    # Fan speeds: 1200-2200 RPM (mostly normal, occasional low)
    fan1_choice = random.choices([1, 2], weights=[80, 20])[0]  # 80% normal, 20% low
    if fan1_choice == 1:
        fan1 = random.randint(1200, 2200)
    else:
        fan1 = random.randint(800, 1199)
    
    fan2_choice = random.choices([1, 2], weights=[80, 20])[0]  # 80% normal, 20% low
    if fan2_choice == 1:
        fan2 = random.randint(1200, 2200)
    else:
        fan2 = random.randint(800, 1199)
    
    # Add timestamp
    timestamp = datetime.now().isoformat()
    
    return JSONResponse({
        "@odata.context": "/redfish/v1/$metadata#Thermal.Thermal",
        "@odata.id": "/redfish/v1/Chassis/1/Thermal",
        "@odata.type": "#Thermal.v1_6_0.Thermal",
        "Id": "Thermal",
        "Name": "Thermal",
        "Temperatures": [
            {
                "@odata.id": "/redfish/v1/Chassis/1/Thermal#/Temperatures/CPU",
                "MemberId": "CPU",
                "Name": "CPU_Temperature",
                "ReadingCelsius": cpu_temp,
                "Status": {"State": "Enabled", "Health": "OK"},
                "UpperThresholdCritical": 90,
                "UpperThresholdFatal": 95
            },
            {
                "@odata.id": "/redfish/v1/Chassis/1/Thermal#/Temperatures/Ambient",
                "MemberId": "Ambient",
                "Name": "Ambient_Temperature",
                "ReadingCelsius": ambient_temp,
                "Status": {"State": "Enabled", "Health": "OK"},
                "UpperThresholdCritical": 38,
                "UpperThresholdFatal": 42
            }
        ],
        "Fans": [
            {
                "@odata.id": "/redfish/v1/Chassis/1/Thermal#/Fans/Fan1",
                "MemberId": "Fan1",
                "Name": "Fan1",
                "Reading": fan1,
                "ReadingUnits": "RPM",
                "Status": {"State": "Enabled", "Health": "OK"},
                "LowerThresholdCritical": 600,
                "LowerThresholdFatal": 400
            },
            {
                "@odata.id": "/redfish/v1/Chassis/1/Thermal#/Fans/Fan2",
                "MemberId": "Fan2",
                "Name": "Fan2",
                "Reading": fan2,
                "ReadingUnits": "RPM",
                "Status": {"State": "Enabled", "Health": "OK"},
                "LowerThresholdCritical": 600,
                "LowerThresholdFatal": 400
            }
        ],
        "Timestamp": timestamp
    })

@app.get("/redfish/v1/Chassis/1")
def get_chassis():
    return JSONResponse({
        "@odata.context": "/redfish/v1/$metadata#Chassis.Chassis",
        "@odata.id": "/redfish/v1/Chassis/1",
        "@odata.type": "#Chassis.v1_15_0.Chassis",
        "Id": "1",
        "Name": "System Chassis",
        "ChassisType": "RackMount",
        "Status": {"State": "Enabled", "Health": "OK"},
        "PowerState": system_state["power_state"]
    })

@app.get("/redfish/v1/Systems/1")
def get_system():
    return JSONResponse({
        "@odata.context": "/redfish/v1/$metadata#ComputerSystem.ComputerSystem",
        "@odata.id": "/redfish/v1/Systems/1",
        "@odata.type": "#ComputerSystem.v1_15_0.ComputerSystem",
        "Id": "1",
        "Name": "System",
        "SystemType": "Physical",
        "Status": {"State": "Enabled", "Health": "OK"},
        "PowerState": system_state["power_state"]
    })

@app.post("/redfish/v1/Systems/1/Actions/ComputerSystem.Reset")
async def reset_system(reset_type: Dict[str, str]):
    reset_action = reset_type.get("ResetType", "PowerCycle")
    system_state["last_action"] = {
        "action": "Reset",
        "type": reset_action,
        "timestamp": datetime.now().isoformat()
    }
    
    # Simulate power cycle
    if reset_action == "PowerCycle":
        system_state["power_state"] = "Off"
        # Simulate delay
        await asyncio.sleep(2)
        system_state["power_state"] = "On"
    
    return JSONResponse({
        "Message": f"System {reset_action} initiated successfully",
        "Timestamp": datetime.now().isoformat()
    })

@app.post("/redfish/v1/Chassis/1/Thermal/Actions/Thermal.SetFanSpeed")
async def set_fan_speed(fan_params: Dict[str, Any]):
    fan_id = fan_params.get("FanId", "Fan1")
    rpm = fan_params.get("rpm", 1800)
    
    system_state["fan_speed"] = rpm
    system_state["last_action"] = {
        "action": "SetFanSpeed",
        "fan_id": fan_id,
        "rpm": rpm,
        "timestamp": datetime.now().isoformat()
    }
    
    return JSONResponse({
        "Message": f"Fan {fan_id} speed set to {rpm} RPM",
        "Timestamp": datetime.now().isoformat()
    })

@app.get("/redfish/v1/")
def get_root():
    return JSONResponse({
        "@odata.context": "/redfish/v1/$metadata",
        "@odata.id": "/redfish/v1/",
        "@odata.type": "#ServiceRoot.v1_15_0.ServiceRoot",
        "Id": "RootService",
        "Name": "Root Service",
        "RedfishVersion": "1.15.0",
        "UUID": "87654321-4321-4321-4321-210987654321",
        "Chassis": {"@odata.id": "/redfish/v1/Chassis"},
        "Systems": {"@odata.id": "/redfish/v1/Systems"},
        "Managers": {"@odata.id": "/redfish/v1/Managers"}
    })

if __name__ == "__main__":
    import uvicorn
    import asyncio
    uvicorn.run(app, host="0.0.0.0", port=2453, log_level="info") 