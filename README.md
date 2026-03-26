# Autonomous Researcher `OpenClaw`

The fully operational, intelligent search-to-synthesis agent. Uses Playwright + OpenClaw to traverse the DOM, manage a persistent JSON Scratchpad, and intelligently output a polished synthesis dossier based on live internet data.

## Requirements
- Python 3.10+
- Groq API Key

## 🛠️ Setup
1. Define a `.env` file referencing your LLM provider format:
   ```
   GROQ_API_KEY="gsk_............."
   ```

2. Activate environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```

## 🚀 Running
- To run the Sandbox Phase 1 Test (basic mechanics):
  `python sandbox.py`
  
- To run the Full Autonomous Researcher (Scout -> Exploration -> Memory -> Synthesis):
  `python agent_loop.py`
  (Requires that `.env` is set up with a Groq specific API Key)

*Check `agent_loop.py` at the bottom to configure the target subject parameters!*
