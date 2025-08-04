import os
import time
import re
from dotenv import load_dotenv
from openai import OpenAI
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from storage.timeseries import TimeSeriesStorage
from agents.redfish_wrapper import RedfishWrapper
import sqlite3
import json
from typing import Optional, Union, List, Dict, Any

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("Warning: OPENAI_API_KEY not set. Agentic workflow features will not work.")
    client = None
else:
    try:
        client = OpenAI(api_key=api_key)
        print("OpenAI client initialized successfully.")
    except Exception as e:
        print(f"Error initializing OpenAI client: {e}")
        client = None

router = APIRouter()
storage = TimeSeriesStorage()

# Simple session management for multi-turn conversations
action_sessions = {}  # session_id -> {action_obj, bmc_name, timestamp}

# --- Models ---
class AgenticQueryRequest(BaseModel):
    query: str
    bmc_name: str = "DemoBMC1"
    session_id: Optional[str] = None

class AgenticQueryResponse(BaseModel):
    response: str
    agent_type: str
    sql_query: Optional[str] = None
    action: Optional[Dict[str, Any]] = None
    raw_result: Optional[Union[Dict[str, Any], List[Dict[str, Any]]]] = None
    session_id: Optional[str] = None

# --- Helper: GPT classification ---
def classify_query(query: str, session_id: str = None) -> str:
    """Use GPT to classify the query as 'data_query', 'action_request', 'conversational', or 'action_continuation'"""
    if not client:
        return 'unknown'
    
    # Check if this is a continuation of an action request
    if session_id and session_id in action_sessions:
        session = action_sessions[session_id]
        # If we have a pending action with missing params, check if this looks like a parameter value
        if session.get('action_obj', {}).get('missing_params'):
            # Enhanced heuristic: check for parameter-like responses
            query_lower = query.strip().lower()
            
            # Common parameter patterns
            parameter_patterns = [
                # Fan IDs
                r'^fan[0-9]+$', r'^fan[0-9]+$', r'^all$',
                # Numbers (RPM, temperature, etc.)
                r'^[0-9]+$', r'^[0-9]+\s*rpm$', r'^[0-9]+\s*c$',
                # Short responses that are likely parameters
                r'^[a-z0-9_]+$', r'^[a-z0-9_-]+$'
            ]
            
            for pattern in parameter_patterns:
                if re.match(pattern, query_lower):
                    return 'action_continuation'
            
            # Additional checks for short responses that don't look like questions
            if (len(query.strip()) < 30 and 
                not query_lower.startswith(('what', 'how', 'why', 'when', 'where', 'show', 'get', 'tell', 'can', 'will', 'do', 'is', 'are')) and
                not query_lower.endswith('?')):
                return 'action_continuation'
    
    prompt = f"""
You are an expert BMC management assistant. Classify the following user query as one of these types:

1. 'data_query' - if the user is asking for specific information, status, or data from the BMC system (temperature, sensor readings, alerts, etc.)
2. 'action_request' - if the user wants to perform an action on the BMC (like reboot, set fan speed, power cycle, etc.)
3. 'conversational' - if the user is just saying hello, greetings, casual conversation, or simple pleasantries

Only reply with 'data_query', 'action_request', or 'conversational'.

User query: {query}
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}]
        )
        label = resp.choices[0].message.content.strip().lower()
        if 'data_query' in label:
            return 'data_query'
        elif 'action_request' in label:
            return 'action_request'
        elif 'conversational' in label:
            return 'conversational'
        else:
            return 'conversational'  # Default to conversational for unknown queries
    except Exception as e:
        print(f"Error in classify_query: {e}")
        return 'conversational'  # Default to conversational

# --- SQL Agent ---
def run_sql_agent(query: str, bmc_name: str) -> (str, str, dict):
    """Use GPT to generate SQL, run it, and return the result."""
    if not client:
        return "OpenAI API not configured. Please set OPENAI_API_KEY environment variable.", "", {}
    
    # Get DB schema
    schema = """
Table: sensor_data
Columns: bmc_name (TEXT), sensor_name (TEXT), value (REAL), unit (TEXT), timestamp (INTEGER)
"""
    prompt = f"""
You are a helpful assistant. Given the following user question and the table schema, write a single SQLite SQL query to answer the question. 

IMPORTANT: 
1. Output ONLY the raw SQL query without any markdown formatting, code blocks, or additional text. Just the SQL statement.
2. When the user asks about a specific BMC (like DemoBMC1, DemoBMC2), use the bmc_name column to filter by that BMC.
3. For "latest data" queries, get the most recent data for each sensor from the specified BMC.

Schema:
{schema}

Current BMC context: {bmc_name}

User question: {query}
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}]
        )
        sql = resp.choices[0].message.content.strip()
        
        # Clean up SQL if it contains markdown formatting
        if sql.startswith('```'):
            lines = sql.split('\n')
            sql = '\n'.join([line for line in lines if not line.startswith('```') and line.strip()])
        
        sql = sql.strip()
    except Exception as e:
        return f"Error generating SQL: {e}", "", {}
    # Run SQL
    try:
        conn = sqlite3.connect(storage.db_path)
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        columns = [desc[0] for desc in cur.description]
        result = [dict(zip(columns, row)) for row in rows]
        conn.close()
    except Exception as e:
        return f"SQL error: {e}", sql, {}
    # Limit result size to prevent context length issues
    max_rows = 100
    if len(result) > max_rows:
        result_limited = result[:max_rows]
        result_summary = f"Showing first {max_rows} of {len(result)} total records"
    else:
        result_limited = result
        result_summary = ""
    
    # Create a smart summary based on the data
    if not result_limited:
        return f"No data found for your query: {query}", sql, result
    
    # For datasets with more than 10 records, create a statistical summary instead of sending all data
    if len(result_limited) > 10:
        # Create a statistical summary
        summary_stats = create_data_summary(result_limited, query)
        return summary_stats, sql, result
    
    # For smaller datasets, use GPT for natural language summary
    try:
        # Limit the data sent to GPT
        data_for_gpt = json.dumps(result_limited[:10])  # Only send first 10 rows to GPT
        
        summary_prompt = f"""
Given the following SQL query and result, answer the user's question in natural language.

User question: {query}
SQL: {sql}
Result: {data_for_gpt}
{result_summary}
"""
        resp2 = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": summary_prompt}]
        )
        answer = resp2.choices[0].message.content.strip()
        return answer, sql, result
    except Exception as e:
        # Fallback to simple summary if GPT fails
        return create_simple_summary(result_limited, query), sql, result

# --- Helper: Create data summary ---
def create_data_summary(data: List[Dict[str, Any]], query: str) -> str:
    """Create a statistical summary of the data without using GPT"""
    if not data:
        return f"No data found for your query: {query}"
    
    # Get column names from first row
    columns = list(data[0].keys())
    
    # Create summary based on data type and content
    summary_parts = []
    
    # Count total records
    summary_parts.append(f"Found {len(data)} records")
    
    # Analyze numeric columns
    numeric_columns = []
    for col in columns:
        if col in ['value', 'timestamp'] and data[0].get(col) is not None:
            try:
                float(data[0][col])
                numeric_columns.append(col)
            except (ValueError, TypeError):
                pass
    
    if numeric_columns:
        for col in numeric_columns:
            values = [row[col] for row in data if row.get(col) is not None]
            if values:
                try:
                    values = [float(v) for v in values]
                    avg_val = sum(values) / len(values)
                    min_val = min(values)
                    max_val = max(values)
                    summary_parts.append(f"{col}: avg={avg_val:.2f}, min={min_val}, max={max_val}")
                except (ValueError, TypeError):
                    pass
    
    # Show sample of unique values for categorical columns
    categorical_columns = [col for col in columns if col not in numeric_columns]
    for col in categorical_columns:
        unique_values = list(set(row.get(col) for row in data if row.get(col) is not None))
        if len(unique_values) <= 5:
            summary_parts.append(f"{col}: {', '.join(map(str, unique_values))}")
        else:
            summary_parts.append(f"{col}: {len(unique_values)} unique values")
    
    # Show first few records as examples
    if len(data) <= 5:
        summary_parts.append("All records shown above")
    else:
        summary_parts.append(f"Showing first {min(5, len(data))} records as examples")
    
    return ". ".join(summary_parts)

def create_simple_summary(data: List[Dict[str, Any]], query: str) -> str:
    """Create a simple summary when GPT is not available"""
    if not data:
        return f"No data found for your query: {query}"
    
    count = len(data)
    if count == 1:
        return f"Found 1 record for your query: {query}"
    else:
        return f"Found {count} records for your query: {query}"

# --- Helper: Get current sensor values ---
def get_current_sensor_values(bmc_name: str) -> dict:
    """Get current sensor values from the database for better suggestions"""
    try:
        conn = sqlite3.connect(storage.db_path)
        cur = conn.cursor()
        cur.execute('''
            SELECT sensor_name, value, unit 
            FROM sensor_data 
            WHERE bmc_name = ? 
            AND timestamp = (
                SELECT MAX(timestamp) 
                FROM sensor_data 
                WHERE bmc_name = ? AND sensor_name = sensor_data.sensor_name
            )
        ''', (bmc_name, bmc_name))
        rows = cur.fetchall()
        conn.close()
        
        current_values = {}
        for row in rows:
            current_values[row[0]] = {"value": row[1], "unit": row[2]}
        return current_values
    except Exception as e:
        print(f"Error getting current sensor values: {e}")
        return {}

# --- Redfish Agent ---
async def run_redfish_agent(query: str, bmc_name: str) -> (str, dict):
    """Use GPT to map user intent to Redfish action and execute it."""
    if not client:
        return "OpenAI API not configured. Please set OPENAI_API_KEY environment variable.", {}
    
    # Get current sensor values for better suggestions
    current_sensor_values = get_current_sensor_values(bmc_name)
    
    # Enhanced action definitions with thresholds and valid values
    actions = [
        {
            "name": "SetFanSpeed", 
            "params": ["fan_id", "rpm"],
            "description": "Set the speed of system fans",
            "thresholds": {
                "rpm": {"min": 1000, "max": 3000, "unit": "RPM"},
                "fan_id": {"values": ["Fan1", "Fan2", "Fan3", "all"], "description": "Fan identifier"}
            },
            "current_values": {
                "Fan1": current_sensor_values.get("Fan1", {}).get("value", "unknown"),
                "Fan2": current_sensor_values.get("Fan2", {}).get("value", "unknown")
            }
        },
        {
            "name": "PowerCycle", 
            "params": [],
            "description": "Power cycle the system (shutdown and restart)",
            "thresholds": {},
            "current_values": {}
        },
        {
            "name": "Reboot", 
            "params": [],
            "description": "Reboot the system",
            "thresholds": {},
            "current_values": {}
        },
        {
            "name": "SetPowerLimit", 
            "params": ["watts"],
            "description": "Set system power limit",
            "thresholds": {
                "watts": {"min": 100, "max": 1000, "unit": "Watts"}
            },
            "current_values": {"current_power": 450}
        }
    ]
    
    # Create detailed action descriptions for the AI
    actions_str = "\n".join([
        f"- {a['name']}: {a['description']}" + 
        (f" (params: {', '.join(a['params'])})" if a['params'] else " (no params)") +
        (f" - Valid ranges: {a['thresholds']}" if a['thresholds'] else "")
        for a in actions
    ])
    
    prompt = f"""
You are an expert BMC automation agent. Given the user request, map it to one of the following Redfish actions and extract the required parameters. 

CRITICAL RULES:
1. DO NOT make assumptions about missing parameters. If a required parameter is not provided, you MUST include it in "missing_params".
2. Only include parameters in "params" if they are explicitly provided by the user.
3. For missing parameters, provide helpful suggestions based on current values and valid ranges.
4. Always provide a clear confirmation_message describing what will happen.

Reply with a JSON object: {{
        "action": <action_name>, 
        "params": {{...}} (only explicitly provided parameters), 
        "missing_params": {{"param": "suggestion"}} (for any required parameters not provided),
        "confirmation_message": "Natural language description of what will happen"
    }}

Supported actions with thresholds and current values:
{actions_str}

Current sensor values for {bmc_name}: {current_sensor_values}

User request: {query}
"""
    try:
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}]
        )
        action_obj = json.loads(resp.choices[0].message.content)
    except Exception as e:
        return f"Could not parse action: {e}", {}
    
    if not action_obj.get("action"):
        return "Sorry, I couldn't map your request to a supported action.", action_obj
    
    # Check for missing parameters
    if action_obj.get("missing_params"):
        missing_info = []
        for param, suggestion in action_obj["missing_params"].items():
            missing_info.append(f"• {param}: {suggestion}")
        
        # Create a session for this action request
        import uuid
        session_id = str(uuid.uuid4())
        action_sessions[session_id] = {
            'action_obj': action_obj,
            'bmc_name': bmc_name,
            'timestamp': time.time()
        }
        
        return f"I need more information to execute this action. Please provide:\n" + "\n".join(missing_info), {"session_id": session_id, **action_obj}
    # Get confirmation message
    confirmation_msg = action_obj.get("confirmation_message", f"I will execute the {action_obj['action']} action.")
    
    # Call RedfishWrapper
    # (For demo, use static credentials)
    wrapper = RedfishWrapper(
        uri="http://localhost:2453", username="admin", password="password"
    )
    try:
        # Now we can properly await the async function
        result = await wrapper.perform_action(action_obj["action"], action_obj.get("params", {}))
        reply = f"✅ {confirmation_msg}\n\nResult: {result}"
        
        # Store the action in the database
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': action_obj["action"],
                'action': action_obj["action"],
                'params': action_obj.get("params", {}),
                'triggered_by': {'sensor_name': 'AI', 'value': 0, 'unit': 'N/A'}
            },
            'result': result,
            'timestamp': int(time.time()),
            'source': 'ai'
        })
        
    except Exception as e:
        reply = f"❌ Error executing action: {e}"
        result = {}
        
        # Store the failed action
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': action_obj["action"],
                'action': action_obj["action"],
                'params': action_obj.get("params", {}),
                'triggered_by': {'sensor_name': 'AI', 'value': 0, 'unit': 'N/A'}
            },
            'result': {'error': str(e)},
            'timestamp': int(time.time()),
            'source': 'ai'
        })
    
    return reply, action_obj

# --- Action Continuation Agent ---
async def run_action_continuation_agent(query: str, session_id: str, bmc_name: str) -> (str, dict):
    """Handle continuation of action requests with missing parameters."""
    if session_id not in action_sessions:
        return "Session expired. Please start your action request again.", {}
    
    session = action_sessions[session_id]
    action_obj = session['action_obj']
    missing_params = action_obj.get('missing_params', {})
    
    if not missing_params:
        return "No missing parameters to fill. Please start a new action request.", {}
    
    # Try to map the user's response to the missing parameters
    # For SetFanSpeed actions, handle fan_id and rpm more intelligently
    if action_obj['action'] == 'SetFanSpeed':
        query_lower = query.strip().lower()
        
        # Check if this looks like a fan ID
        if re.match(r'^fan[0-9]+$', query_lower) or query_lower == 'all':
            param_name = 'fan_id'
            param_value = query.strip()
        # Check if this looks like an RPM value
        elif re.match(r'^[0-9]+$', query_lower) or re.match(r'^[0-9]+\s*rpm$', query_lower):
            param_name = 'rpm'
            param_value = query_lower.replace('rpm', '').strip()
        else:
            # Default to first missing parameter
            param_name = list(missing_params.keys())[0]
            param_value = query.strip()
    else:
        # For other actions, use the first missing parameter
        param_name = list(missing_params.keys())[0]
        param_value = query.strip()
    
    # Update the action object with the provided parameter
    if 'params' not in action_obj:
        action_obj['params'] = {}
    action_obj['params'][param_name] = param_value
    
    # Remove from missing params
    if param_name in action_obj['missing_params']:
        del action_obj['missing_params'][param_name]
    
    # If there are still missing parameters, ask for them
    if action_obj['missing_params']:
        missing_info = []
        for param, suggestion in action_obj["missing_params"].items():
            missing_info.append(f"• {param}: {suggestion}")
        
        # Provide clearer context about what was provided
        context_msg = f"Got it! {param_name} = {param_value}"
        if action_obj['action'] == 'SetFanSpeed' and 'fan_id' in action_obj['params']:
            context_msg += f" (Fan: {action_obj['params']['fan_id']})"
        elif action_obj['action'] == 'SetFanSpeed' and 'rpm' in action_obj['params']:
            context_msg += f" (Speed: {action_obj['params']['rpm']} RPM)"
        
        return f"{context_msg}. I still need:\n" + "\n".join(missing_info), action_obj
    
    # Special case: if we have fan_id but no rpm, ask for rpm
    if action_obj['action'] == 'SetFanSpeed' and 'fan_id' in action_obj['params'] and 'rpm' not in action_obj['params']:
        action_obj['missing_params']['rpm'] = "Please provide the desired RPM (1000-3000)"
        fan_id = action_obj['params']['fan_id']
        return f"Got it! Fan: {fan_id}. I still need:\n• rpm: Please provide the desired RPM (1000-3000)", action_obj
    
    # All parameters provided, execute the action
    confirmation_msg = action_obj.get("confirmation_message", f"I will execute the {action_obj['action']} action.")
    
    # Call RedfishWrapper
    wrapper = RedfishWrapper(
        uri="http://localhost:2453", username="admin", password="password"
    )
    try:
        result = await wrapper.perform_action(action_obj["action"], action_obj.get("params", {}))
        reply = f"✅ {confirmation_msg}\n\nResult: {result}"
        
        # Store the action in the database
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': action_obj["action"],
                'action': action_obj["action"],
                'params': action_obj.get("params", {}),
                'triggered_by': {'sensor_name': 'AI', 'value': 0, 'unit': 'N/A'}
            },
            'result': result,
            'timestamp': int(time.time()),
            'source': 'ai'
        })
        
        # Clear the session
        del action_sessions[session_id]
        
    except Exception as e:
        reply = f"❌ Error executing action: {e}"
        result = {}
        
        # Store the failed action
        storage.store_action({
            'bmc': bmc_name,
            'action': {
                'name': action_obj["action"],
                'action': action_obj["action"],
                'params': action_obj.get("params", {}),
                'triggered_by': {'sensor_name': 'AI', 'value': 0, 'unit': 'N/A'}
            },
            'result': {'error': str(e)},
            'timestamp': int(time.time()),
            'source': 'ai'
        })
    
    return reply, action_obj

# --- Conversational Agent ---
async def run_conversational_agent(query: str, bmc_name: str) -> (str, dict):
    """Handle casual conversation, greetings, and simple interactions."""
    if not client:
        return "Hello! I'm here to help with your BMC management needs.", {}
    
    prompt = f"""
You are a friendly BMC management assistant. The user is engaging in casual conversation or simple greetings.

Current BMC: {bmc_name}

User message: {query}

Respond in a friendly, conversational manner. Keep responses brief and warm. You can:
- Greet them back warmly
- Ask how you can help with their BMC management
- Mention that you're here to assist with server monitoring and management
- Be encouraging and helpful

Keep it casual and friendly, but professional. Don't be overly technical unless they ask.
"""
    
    try:
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": prompt}]
        )
        return resp.choices[0].message.content, {}
    except Exception as e:
        return f"Hello! How can I help you with {bmc_name} today?", {}



# --- Health check endpoint ---
@router.get("/api/v1/agent/health")
async def agentic_health():
    """Check if the agentic workflow is available"""
    if not client:
        return {"status": "unavailable", "message": "OpenAI API not configured"}
    
    try:
        # Test the connection with a simple request
        test_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        return {
            "status": "available", 
            "message": "Agentic workflow is ready",
            "test_response": test_response.choices[0].message.content
        }
    except Exception as e:
        return {
            "status": "error", 
            "message": f"OpenAI API error: {str(e)}"
        }

# --- Main endpoint ---
@router.post("/api/v1/agent/query", response_model=AgenticQueryResponse)
async def agentic_query(req: AgenticQueryRequest):
    if not client:
        return AgenticQueryResponse(
            response="Agentic workflow is not available. Please set the OPENAI_API_KEY environment variable to enable AI-powered queries.",
            agent_type='unavailable'
        )
    
    try:
        label = classify_query(req.query, req.session_id)
        
        # Handle action continuation first
        if label == 'action_continuation' and req.session_id:
            answer, action_obj = await run_action_continuation_agent(req.query, req.session_id, req.bmc_name)
            return AgenticQueryResponse(response=answer, agent_type='action_continuation', action=action_obj)
        
        if label == 'data_query':
            answer, sql, raw = run_sql_agent(req.query, req.bmc_name)
            return AgenticQueryResponse(response=answer, agent_type='sql', sql_query=sql, raw_result=raw)
        elif label == 'action_request':
            answer, action_obj = await run_redfish_agent(req.query, req.bmc_name)
            session_id = action_obj.get('session_id') if action_obj else None
            return AgenticQueryResponse(response=answer, agent_type='redfish', action=action_obj, session_id=session_id)
        elif label == 'conversational':
            answer, _ = await run_conversational_agent(req.query, req.bmc_name)
            return AgenticQueryResponse(response=answer, agent_type='conversational')
        else:
            return AgenticQueryResponse(response="Sorry, I couldn't understand your request. Please rephrase.", agent_type='unknown')
    except Exception as e:
        return AgenticQueryResponse(
            response=f"An error occurred while processing your request: {str(e)}",
            agent_type='error'
        ) 