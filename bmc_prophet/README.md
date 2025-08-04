# BMC Prophet – Configurable BMC Orchestrator

A modular, production-ready orchestrator for managing, monitoring, and automating BMC systems using Redfish, agentic workflows, and YAML-driven rules.

---

## Features
- **Data Ingestion & Batching:** Polls Redfish endpoints, batches sensor data, stores in RedisTimeSeries or SQLite
- **Observability:** Tracks sensors, detects failures, threshold breaches, missing data
- **Agentic Workflows:** State-aware agents evaluate batches and trigger actions
- **Automation:** YAML-driven action rules, auto-trigger Redfish events
- **Resilience:** Retry manager, auto-recovery, configurable strategies
- **BMC Connection Management:** Add/remove BMCs, credentials, system types
- **Config-Driven:** All logic, thresholds, and actions are extensible via YAML

---

## Directory Structure

```
bmc_prophet/
├── api/                        # FastAPI endpoints
│   └── ingest.py
├── agents/
│   ├── base.py                 # Agent interface
│   └── redfish_wrapper.py      # Stateful Redfish client
├── automation/
│   └── rule_engine.py          # Rule matching engine
├── connections/
│   └── manager.py              # BMC connection manager
├── config/
│   ├── observability.yaml
│   ├── actions.yaml
│   ├── resilience.yaml
│   ├── connections.yaml
│   └── mappings.yaml
├── observability/
│   ├── sensors.py              # Sensor definitions
│   ├── detectors.py            # Failure detectors
├── resilience/
│   └── retry_manager.py
├── storage/
│   └── timeseries.py           # RedisTimeSeries/SQLite abstraction
├── main.py                     # FastAPI app entrypoint
├── requirements.txt
└── README.md
```

---

## Config Files (YAML)
- `observability.yaml`: Sensors to track, detection rules
- `actions.yaml`: Automation rules (when/then)
- `resilience.yaml`: Retry/backoff, recovery strategies
- `connections.yaml`: List of BMCs, credentials, types
- `mappings.yaml`: Default sensors/actions per system type

---

## Extensibility
- Add new sensors, rules, agents, or recovery strategies by editing YAML
- Plug in new storage backends (Redis, SQLite, etc.)
- Add new agent types or Redfish wrappers for custom logic

---

## Quick Start
1. Configure your BMCs and rules in `config/`
2. Install requirements: `pip install -r requirements.txt`
3. Run: `python main.py`

---

## Next Steps
- Implement ingestion, batching, and storage
- Build observability and rule engine
- Add agentic workflows and Redfish wrappers
- Implement automation, resilience, and connection management
- Document and extend as needed
