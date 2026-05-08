from dotenv import load_dotenv
import os
from datetime import datetime
from chatlib import get_agent_model
from prompts import ORCHESTRATOR_PROMPT, CAMPAIGN_AGENT_PROMPT, APPOINTMENT_AGENT_PROMPT, SUGGESTION_AGENT_PROMPT
from tools.database import read_client_records, write_health_score, READ_CLIENT_RECORDS_TOOL, WRITE_HEALTH_SCORE_TOOL
from tools.email import send_email, SEND_EMAIL_TOOL
from tools.reporting import parse_agent_json, format_email, FORMAT_REPORT_TOOL
from rag.rag import rag

load_dotenv()
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")

# Helper function for logging agent results
def _init_log(client_name, timestamp):
    os.makedirs(LOG_DIR, exist_ok=True)
    safe_name = client_name.replace(" ", "_")
    path = os.path.join(LOG_DIR, f"{timestamp}_{safe_name}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"=== Job: {client_name} ===\n")
        f.write(f"Timestamp: {timestamp}\n\n")
    return path

# Helper function for loggin agent results
def _log(path, section, content):
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"--- {section} ---\n")
        f.write(content.strip())
        f.write("\n\n")

# Tool for retrieving db records or RAG docs
def analysis_execute_tool(name, args):
    if name == "read_client_records":
        records = read_client_records(args["client_name"], args.get("max_records", 30))
        return str(records)
    if name == "rag":
        return rag(args["query"], args.get("k", 3))
    return f"Unknown tool: {name}"


### Sub-agent dispatch functions ###

def run_campaign_agent(client_name):
    print(f"Running campaign agent for {client_name}")
    agent = get_agent_model()
    return agent.run(
        CAMPAIGN_AGENT_PROMPT,
        f"Analyze campaign metrics for client: {client_name}",
        [READ_CLIENT_RECORDS_TOOL, RAG_TOOL],
        analysis_execute_tool,
    )

def run_appointment_agent(client_name):
    print(f"Running appointment agent for {client_name}")
    agent = get_agent_model()
    return agent.run(
        APPOINTMENT_AGENT_PROMPT,
        f"Analyze appointment metrics for client: {client_name}",
        [READ_CLIENT_RECORDS_TOOL, RAG_TOOL],
        analysis_execute_tool,
    )

def run_suggestion_agent(client_name, campaign_report, appointment_report):
    print(f"Running suggestion agent for {client_name}")
    agent = get_agent_model()
    msg = f"Client: {client_name}\n\nCampaign Report:\n{campaign_report}\n\nAppointment Report:\n{appointment_report}"
    return agent.run(
        SUGGESTION_AGENT_PROMPT,
        msg,
        [],
        lambda name, args: "",
    )


### Orchestrator functions ###

# Allow orchestrator to run other agents
# Return the result of the tool call
def orchestrator_execute_tool(client_name, args):
    if client_name == "run_campaign_agent":
        log_path  = _init_log(client_name, datetime.now().strftime("%Y-%m-%d_%H-%M-%S")) # Only init logs when needed, not for all agent actions
        result = run_campaign_agent(args["client_name"])
        _log(log_path, "Campaign Agent Report", result)
        return result
    
    elif client_name == "run_appointment_agent":
        log_path  = _init_log(client_name, datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
        result = run_appointment_agent(args["client_name"])
        _log(log_path, "Appointment Agent Report", result)
        return result
    
    elif client_name == "run_suggestion_agent":
        log_path  = _init_log(client_name, datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
        result = run_suggestion_agent(
            args["client_name"],
            args["campaign_report"],
            args["appointment_report"],
        )
        _log(log_path, "Suggestion Agent Report", result)
        return result
    
    elif client_name == "write_health_score":
        write_health_score(args)
        return "Health score saved"
    
    elif client_name == "format_report":
        campaign = args["campaign"] if isinstance(args["campaign"], dict) else parse_agent_json(args["campaign"])
        appointment = args["appointment"] if isinstance(args["appointment"], dict) else parse_agent_json(args["appointment"])
        return format_email(
            args["client_name"],
            args["health_score"],
            campaign,
            appointment,
            args.get("suggestions"),
        )
    
    elif client_name == "send_email":
        send_email(args["target"], args["subject"], args["body"])
        return "Email sent"

    return f"BAD TOOL CALLED: {client_name}"

# Run orchestrator for analyzing one client
def run_orchestrator(client_name):
    # Setup logging
    log_path  = _init_log(client_name, datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
    
    print(f"Starting orchestrator for {client_name}")
    agent = get_agent_model()
    email_recipient = os.getenv("EMAIL_RECIPIENT")
    result = agent.run(
        ORCHESTRATOR_PROMPT,
        f"Evaluate the health of client '{client_name}' and send the report to {email_recipient}.",
        [
            RUN_CAMPAIGN_AGENT_TOOL,
            RUN_APPOINTMENT_AGENT_TOOL,
            RUN_SUGGESTION_AGENT_TOOL,
            WRITE_HEALTH_SCORE_TOOL,
            FORMAT_REPORT_TOOL,
            SEND_EMAIL_TOOL,
        ],
        orchestrator_execute_tool,
    )
    _log(log_path, "Orchestrator Summary", result)
    return result


### Tool Schemas ###

RAG_TOOL = {
    "name": "rag",
    "description": "Retrieve relevant dental industry benchmark context from the knowledge base.",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query for retrieving benchmarks"},
            "k": {"type": "integer", "description": "Number of results to return"},
        },
        "required": ["query"],
    },
}

RUN_CAMPAIGN_AGENT_TOOL = {
    "name": "run_campaign_agent",
    "description": "Analyze a client's ad campaign metrics (CTR, ROAS, spend) against dental industry benchmarks. Returns a report with a JSON score block.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string"},
        },
        "required": ["client_name"],
    },
}

RUN_APPOINTMENT_AGENT_TOOL = {
    "name": "run_appointment_agent",
    "description": "Analyze a client's appointment metrics (show rate, cancellations, returning patients) against dental industry benchmarks. Returns a report with a JSON score block.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string"},
        },
        "required": ["client_name"],
    },
}

RUN_SUGGESTION_AGENT_TOOL = {
    "name": "run_suggestion_agent",
    "description": "Generate actionable recommendations based on campaign and appointment reports. Only call this if the overall health score is not high.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string"},
            "campaign_report": {"type": "string", "description": "Full text output from run_campaign_agent"},
            "appointment_report": {"type": "string", "description": "Full text output from run_appointment_agent"},
        },
        "required": ["client_name", "campaign_report", "appointment_report"],
    },
}