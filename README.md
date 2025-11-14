# Prize Distribution System (SQL + Streamlit)

A simple Streamlit app that stores competition entries (participant name, domain, score) in a local SQLite DB and computes 1st / 2nd / 3rd prizes per domain.

## Features
- Add entries via a clean Streamlit UI
- Store entries in SQLite (`prizes.db`)
- Compute winners per domain (top 3)
- Download winners CSV
- Load sample data and reset DB

## Files
- `app.py` — main Streamlit app
- `requirements.txt` — dependencies (`streamlit`, `pandas`)
- `.gitignore` — recommended ignore file (see below)

## Quick start (local)
1. Install Python 3.8+ and create a virtual environment (recommended).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
