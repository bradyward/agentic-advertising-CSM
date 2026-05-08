# Dental Agency CSM Agent
**CS 497 — Generative AI Agent Development | Boise State University | Spring 2026**

An agentic AI system that evaluates dental marketing agency clients and sends health report emails. Given a client name, the system analyzes ad campaign performance and appointment metrics against industry benchmarks, scores each area, and delivers a report to the company over email.

---

## Architecture

Four agents using Anthropic SDK with a hierarchical orchestration pattern:

- **Orchestrator** — manages the full workflow, dispatches sub-agents, computes health score, sends email
- **Campaign Agent** — scores CTR, ROAS, and ad spend against dental industry benchmarks
- **Appointment Agent** — scores show rate, cancellations, and patient retention against benchmarks
- **Suggestion Agent** — generates 3–5 recommendations; only invoked when health is poor

The campaign and appointment agents run independently. Each uses two tools: `read_client_records` and `rag()`. The orchestrator uses the agent outputs to decide whether to invoke the suggestion agent, then writes scores to the database and sends the report.

---

## Setup

**Prerequisites:** Python 3.11+, Git Bash or WSL (for `setup.sh`)

**1. Clone and configure environment**
```bash
cp .env.example .env
# Fill in your values in .env
```

**2. Run setup**
```bash
bash setup.sh
```
This creates a virtual environment, installs dependencies, initializes the database, loads client data, and builds the RAG vector store.

**(OPTIONAL) 3. Add benchmark documents**

Place `.txt` files containing industry benchmarks in `data/` before running `setup.sh`. The RAG pipeline embeds everything in that directory. Data for dental advertising has been assembled and included already.

---

## Running

```bash
# Single client
python run.py "Client Name"

# All clients in the database
python run.py --all
```

Logs for each run are saved to `logs/timestamp_clientname.txt`.


---

## Environment Variables

Copy `.env.example` to `.env` and fill in the following:

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `MODEL_CHAT` | Claude model ID (e.g. `claude-haiku-4-5`) |
| `GMAIL_ADDRESS` | Gmail address to send reports from |
| `GMAIL_APP_PASSWORD` | Gmail App Password — generate at myaccount.google.com/apppasswords |
| `EMAIL_RECIPIENT` | Address to receive the weekly reports |
