import json
import re

# Verify an agent's output format is json
def parse_agent_json(response):
    match = re.search(r"```json\s*(\{.*?\})\s*```", response, re.DOTALL)
    if not match:
        print("Agent response not JSON")
        raise
    return json.loads(match.group(1))

def format_email(client_name, health_score, campaign, appointment, suggestions=None):
    body = f"""Client: {client_name} | Health Score: {int(health_score)}/10 — {"ACTION REQUIRED" if suggestions else "Healthy"}

    ### Ad Campaign Performance ###
    Score: {campaign['overall_campaign_score']}/10
    Issues: {', '.join(campaign.get('flags', [])) or 'None'}

    ### Appointment Performance ###
    Score: {appointment['overall_appointment_score']}/10
    Issues: {', '.join(appointment.get('flags', [])) or 'None'}
    """

    if suggestions:
        body += f"\n\n### Recommendations ###\n{suggestions}"
    return body


### Tool Schemas ###

FORMAT_REPORT_TOOL = {
    "name": "format_report",
    "description": "Format campaign and appointment scores into an email for humans to read.",
    "input_schema": {
        "type": "object",
        "properties": {
            "client_name": {"type": "string"},
            "health_score": {"type": "number", "description": "Overall health score 0-10"},
            "campaign": {"type": "object", "description": "Processed campaign JSON block from campaign agent"},
            "appointment": {"type": "object", "description": "Processed appointment JSON block from appointment agent"},
            "suggestions": {"type": "string", "description": "Output from suggestion agent if the client needs improvement, otherwise omit"},
        },
        "required": ["client_name", "health_score", "campaign", "appointment"],
    },
}
