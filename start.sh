#!/bin/sh
# Mac/Linux: run with  sh start.sh
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && python app.py
