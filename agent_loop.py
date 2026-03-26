import os
import json
from groq import Groq
from openclaw import OpenClaw
from scratchpad import Scratchpad
from dom_cleaner import clean_dom
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are an Autonomous Research Agent powered by OpenClaw. 
Your goal is to fill out your Scratchpad by exploring the internet.

RULES AND HINTS:
- You can only perform ONE action per step.
- If you want to search, use the 'search_web' action with a 'query'.
- EXTRACT AGGRESSIVELY: Whenever you read a page, extract heavily detailed SENTENCES and PARAGRAPHS of information. Do not just extract 1-word keywords like "Stanford" or "Chicago". Explain exactly what happened, when, and the context.
- MOVE FAST: Do not get stuck on one topic! Once you find the answer to an unanswered question, cross ONLY THAT ONE question off the `unanswered_questions` list. DO NOT delete the other questions in the array!
- Immediately execute a 'search_web' action specifically for the NEXT unanswered question (e.g. "[Target] competitors and rivals" or "[Target] awards").
- NEVER use the 'complete' action as long as there are still questions remaining in the `unanswered_questions` array! Keep iterating until step 15.

Respond STRICTLY in exactly this JSON format:
{
  "thought": "Explain what you are doing, why, and what information you found. Always provide a CSS selector if using click.",
  "action": {
    "type": "search_web" | "goto" | "click" | "complete",
    "params": {
       "url": "optional url for goto",
       "query": "optional text query for search_web",
       "selector": "optional CSS selector for click (e.g. 'a.title')"
    }
  },
  "scratchpad_updates": {
    "name": "Target name",
    "known_urls": ["url1"],
    "executive_summary": "High-level summary of who they are.",
    "early_life_and_education": ["Detail 1"],
    "job_history_and_promotions": ["Role 1 - Year"],
    "achievements_and_awards": ["Award 1"],
    "social_media_profiles": ["LinkedIn URL", "Twitter URL"],
    "competitors_and_rivals": ["Competitor 1"],
    "latest_news_and_events": ["News 1"],
    "unanswered_questions": ["What is their educational background?"]
  }
}
CRITICAL JSON RULE: `unanswered_questions` MUST BE an array of strings like `["Question 1"]`. Never format it as `{ "Question 1" }`.
"""

def generate_decision(dom: str, scratchpad: Scratchpad, client: Groq):
    user_prompt = f"""
    --- CURRENT SCRATCHPAD STATE ---
    {scratchpad.get_context()}
    
    --- CLEANED DOM OF CURRENT PAGE ---
    {dom}
    
    What is your next step? Output valid JSON matching the schema.
    """
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        response_format={ "type": "json_object" }
    )
    
    decision_text = response.choices[0].message.content
    try:
        return json.loads(decision_text)
    except json.JSONDecodeError:
        print("LLM returned malformed JSON.")
        return None

def run_agent_loop(target_name: str, max_steps=5):
    if not os.environ.get("GROQ_API_KEY"):
        print("❌ Please provide a GROQ_API_KEY in the .env file to run the loop.")
        return

    # Delete existing scratchpad to avoid state-bleeding between different runs
    if os.path.exists("scratchpad.json"):
        os.remove("scratchpad.json")

    client = Groq()
    scratchpad = Scratchpad()
    scratchpad.update({
        "name": target_name,
        "unanswered_questions": [
            f"What is the executive summary for {target_name}?",
            "What is their early life and educational background?", 
            "What is their chronological job history and list of promotions?",
            "What are their notable achievements or awards?",
            "What are their verified social media profiles (LinkedIn/GitHub/X)?",
            "Who are their main business competitors or rivals?",
            "What are the latest news updates or recent events involving them?"
        ]
    })
    
    claw = OpenClaw(headless=True)
    step = 0
    
    try:
        # Initial Bootstrap Navigation
        print(f"Scout Phase: Searching Bing for {target_name}")
        claw.search_web(target_name)
        
        while step < max_steps:
            print(f"\n--- Step {step + 1} ---")
            
            # 1. Grab Current Site Content & Clean
            raw_html = claw.get_html()
            clean_text = clean_dom(raw_html)
            
            # 2. Get LLM Decision
            print("🧠 LLM is Thinking...")
            decision = generate_decision(clean_text, scratchpad, client)
            if not decision: break
            
            print(f"Thought: {decision.get('thought')}")
            
            # 3. Update State
            if "scratchpad_updates" in decision:
                scratchpad.update(decision["scratchpad_updates"])
            
            # 4. Take Action via OpenClaw
            action = decision.get("action", {})
            a_type = action.get("type", "complete")
            a_params = action.get("params", {})
            
            try:
                if a_type == "complete":
                    print("🎯 Agent reached completion state.")
                    break
                elif a_type == "goto":
                    print(f"🌐 Navigating to {a_params.get('url')}")
                    if a_params.get('url'): claw.goto(a_params.get('url'))
                elif a_type == "search_web":
                    print(f"🔎 Executing Search for '{a_params.get('query')}'")
                    if a_params.get('query'): claw.search_web(a_params.get('query'))
                elif a_type == "click":
                    print(f"🖱️ Clicking {a_params.get('selector')}")
                    if a_params.get('selector'): claw.click(a_params.get('selector'))
                else:
                    print(f"Unknown action: {a_type}")
                    break
            except Exception as e:
                print(f"⚠️ Action failed: {e}")
            
            step += 1
            # Rate Limiting Guard: Groq TPM is very tight on Free Tier (~6000 TPM limit) but user is on paid.
            print("⚡ Moving to next step instantly (Paid Tier).")
                
    finally:
        claw.close()
        
    print("\n📝 Final Scratchpad State:")
    print(scratchpad.get_context())
    
    from synthesizer import generate_dossier
    print("\n--- Synthesis Phase ---")
    generate_dossier("scratchpad.json")

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🕵️‍♂️ AUTONOMOUS RESEARCHER: EXECUTIVE DOSSIER")
    print("="*50)
    
    target_input = input("\nEnter the name of the Founder/CEO you want to research: ")
    
    if not target_input.strip():
        print("Please provide a valid name next time!")
    else:
        print(f"\n🚀 Launching Autonomous Deep Dive on: {target_input}...\n")
        run_agent_loop(target_input.strip(), max_steps=15)
