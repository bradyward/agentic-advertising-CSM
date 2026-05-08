from dotenv import load_dotenv
import sys
from orchestrator import run_orchestrator
import os
from tools.database import get_all_clients


load_dotenv()

def main():
    if len(sys.argv) < 2:
        print('Usage: python run.py "client_name"')
        print('Client names are found in data/clients.csv.\nExample: python run.py "Good Dental"')
        return

    # Validate all env variables
    if not os.getenv("MODEL_CHAT"):
        print("Missing MODEL_CHAT in env")
        return
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Missing ANTHROPIC_API_KEY in env")
        return
    if not os.getenv("GMAIL_ADDRESS"):
        print("Missing GMAIL_ADDRESS in env")
        return
    if not os.getenv("GMAIL_APP_PASSWORD"):
        print("Missing GMAIL_APP_PASSWORD in env")
        return
    if not os.getenv("EMAIL_RECIPIENT"):
        print("Missing EMAIL_RECIPIENT in env")
        return

    if "--all" in sys.argv:
        clients = get_all_clients()
        if not clients:
            print("No clients found in database. Run db/setup_db.py first.")
            return
        print(f"Running for all {len(clients)} clients: {clients}")
        for client in clients:
            print(f"\n=======================================")
            result = run_orchestrator(client)
            print(result)
    else:
        client_name = sys.argv[1]
        print(f"\nRunning for {client_name}")
        result = run_orchestrator(client_name)
        print(result)

if __name__ == "__main__":
    main()
