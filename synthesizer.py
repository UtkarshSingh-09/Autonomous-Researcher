import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

SYNTHESIS_PROMPT = """
You are the Executive Dossier Synthesizer. You take the raw facts collected in the Scratchpad 
and format them into a pristine, professional-grade Markdown corporate intelligence briefing.

Rules:
1. Provide a stunning, highly formatted Markdown output. Use the Target Name as a huge H1 `TITLE: # Target Name`.
2. ONLY use facts gathered in the scratchpad. Do not hallucinate external knowledge.
3. Every single fact must include an elegantly styled INLINE URL CITATION. Format citations like this: `[Source]({URL})`. Also include a 'Confidence Score' from 1-10 based on the source's reputation at the end of the section.
4. DO NOT WRITE PLAIN TEXT WALLS. Use Markdown formatting heavily to make the report look extremely professional and highly readable: 
   - Use `> blockquotes` for the Executive Summary.
   - Use **bolding** for important names, dates, or companies.
   - Use nested bullet points (-) for the Career Trajectory and Achievements.
   - If a section lacks data, explicitly state "*Insufficient intelligence gathered on this sector.*" in italics.
5. Structure the document exactly as follows (keep the exact section titles):

# 📁 CONFIDENTIAL DOSSIER: [Target Name]

## 1. 🎯 Executive Summary
> [High level summary of current position, major influences, and impact. Make this a compelling overview.]

## 2. 🧬 Early Life & Education
[Write a highly detailed paragraph about their hometown, upbringing, schools, and academic background.]

## 3. 📈 Career Trajectory & Promotions
[Write comprehensive, multi-paragraph analysis of their entire career timeline. Mention the dates, the company names in **bold**, and detail their promotions and role impacts extensively.]

## 4. 🏆 Key Achievements & Milestones
[Write detailed paragraphs explaining their major awards, acquisitions, or industry milestones and why they matter.]

## 5. ⚔️ Competitor Landscape
[Write a detailed paragraph exploring their rival CEOs or competing companies. Explain the dynamics of the rivalry.]

## 6. 📰 Recent Updates & Controversies
[Write detailed paragraphs covering breaking news, current events, and any controversies they are currently battling.]

## 7. 🌐 Digital Footprint
[List their verified links with an analysis of their public presence.]
"""

def generate_dossier(scratchpad_file="scratchpad.json"):
    if not os.path.exists(scratchpad_file):
        print(f"No {scratchpad_file} found to synthesize!")
        return None
        
    if not os.environ.get("GROQ_API_KEY"):
        print("❌ Cannot synthesize without a GROQ_API_KEY.")
        return None
        
    client = Groq()
    
    with open(scratchpad_file, 'r', encoding='utf-8') as f:
        scratchpad_data = f.read()
        
    print("✨ Synthesizing Dossier...")
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYNTHESIS_PROMPT},
            {"role": "user", "content": f"Here is the finalized scratchpad:\n{scratchpad_data}"}
        ]
    )
    
    dossier_content = response.choices[0].message.content
    try:
        # Load name to build file name
        data_dict = json.loads(scratchpad_data)
        target_name = data_dict.get("name", "Unknown_Target").replace(" ", "_")
    except Exception:
        target_name = "Unknown_Target"
        
    output_filename = f"{target_name}_Dossier.md"
    
    with open(output_filename, 'w', encoding='utf-8') as f:
        f.write(dossier_content)
        
    print(f"✅ Dossier successfully written to: {os.path.abspath(output_filename)}")
    return output_filename

if __name__ == "__main__":
    generate_dossier()
