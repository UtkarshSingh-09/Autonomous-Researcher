import json
import os
from agent_loop import run_agent_loop
if __name__ == "__main__":
    if os.path.exists("scratchpad.json"):
        os.remove("scratchpad.json")
    run_agent_loop("Elon Musk", max_steps=15)
