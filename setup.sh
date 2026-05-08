#!/bin/bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python db/setup_db.py
python rag/rag.py
mkdir -p logs

echo "Setup complete. To run the agent:"
echo "$ python run.py \"client name\""
echo "OR"
echo "$ python run.py --all"
echo ""
echo "Client names are available in data/clients.csv"
echo "Example: python run.py \"Good Dental\""