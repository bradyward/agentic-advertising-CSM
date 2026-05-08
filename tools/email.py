from dotenv import load_dotenv
import os
import smtplib
from email.mime.text import MIMEText

load_dotenv()

# Send email to target containing the client's health
def send_email(target, subject, body):
    # Load credentials from env
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    gmail_address = os.getenv("GMAIL_ADDRESS")
    if not gmail_address or not gmail_password:
        print("Gmail credentials not set in environment")
        return
    print(f"Sending email to {target}: {subject}")

    # Assemble email object
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = gmail_address
    msg["To"] = target
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_address, gmail_password)
        server.send_message(msg)

    print("Email report sent")


### Tool Schemas ###

SEND_EMAIL_TOOL = {
    "name": "send_email",
    "description": "Send the client health report email through Gmail SMTP.",
    "input_schema": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Recipient email address"},
            "subject": {"type": "string"},
            "body": {"type": "string", "description": "Plain text email body"},
        },
        "required": ["target", "subject", "body"],
    },
}
