import json
import os

class Scratchpad:
    def __init__(self, filename="scratchpad.json"):
        self.filename = filename
        self.state = {
            "name": "",
            "known_urls": [],
            "executive_summary": "",
            "early_life_and_education": [],
            "job_history_and_promotions": [],
            "achievements_and_awards": [],
            "social_media_profiles": [],
            "competitors_and_rivals": [],
            "latest_news_and_events": [],
            "unanswered_questions": []
        }
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                try:
                    loaded_state = json.load(f)
                    self.state.update(loaded_state)
                except json.JSONDecodeError:
                    print(f"Warning: Could not parse {self.filename}. Starting fresh.")

    def save(self):
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def update(self, new_data):
        """
        Merge new data into the scratchpad state.
        new_data should be a dictionary containing keys to update.
        """
        if "name" in new_data and new_data["name"]:
            self.state["name"] = new_data["name"]
            
        if "executive_summary" in new_data and new_data["executive_summary"]:
            self.state["executive_summary"] = new_data["executive_summary"]
            
        array_keys = [
            "known_urls", "early_life_and_education", "job_history_and_promotions",
            "achievements_and_awards", "social_media_profiles", "competitors_and_rivals",
            "latest_news_and_events"
        ]
        
        for key in array_keys:
            if key in new_data:
                for item in new_data[key]:
                    if item not in self.state[key]:
                        self.state[key].append(item)
                    
        if "unanswered_questions" in new_data:
            # Full replacement of unanswered questions makes it easier for LLM to drop answered ones
            self.state["unanswered_questions"] = new_data["unanswered_questions"]
            
        self.save()

    def get_context(self):
        """Returns the state as a formatted JSON string for LLM injection"""
        return json.dumps(self.state, indent=2, ensure_ascii=False)
