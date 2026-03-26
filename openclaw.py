from playwright.sync_api import sync_playwright
import time
import random

class OpenClaw:
    def __init__(self, headless=False):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.page = self.context.new_page()
        # Stealth temporarily disabled for Phase 1 on Python 3.13 due to pkg_resources removal
        
    def human_delay(self, min_ms=500, max_ms=2000):
        delay = random.uniform(min_ms, max_ms) / 1000.0
        time.sleep(delay)
        
    def goto(self, url):
        try:
            self.page.goto(url, timeout=15000, wait_until="domcontentloaded")
            self.human_delay()
        except Exception as e:
            print(f"Could not goto URL '{url}': {e}")
            
    def get_html(self):
        try:
            return self.page.content()
        except Exception as e:
            print(f"Failed to extract HTML (page might be navigating): {e}")
            return ""
        
    def search_web(self, query):
        """Simplifies searching for smaller LLMs so they don't have to navigate and type iteratively."""
        try:
            print(f"🔍 Executing Macro Search: '{query}'")
            # Yahoo Search does not aggressively block headless browsers compared to Bing or DuckDuckGo
            self.goto(f"https://search.yahoo.com/search?p={query.replace(' ', '+')}")
            self.human_delay(1000, 2000)
        except Exception as e:
            print(f"Could not perform macro search: {e}")
        
    def type_text(self, selector, text):
        try:
            self.page.wait_for_selector(selector, timeout=3000)
            self.page.locator(selector).first.fill(text)
            self.human_delay(300, 800)
        except Exception as e:
            print(f"Could not type into '{selector}': {e}")
        
    def click(self, selector):
        try:
            self.page.wait_for_selector(selector, timeout=3000)
            self.page.locator(selector).first.click()
            self.human_delay(800, 1500)
        except Exception as e:
            print(f"Could not click '{selector}': {e}")
        
    def press(self, selector, key):
        try:
            self.page.wait_for_selector(selector, timeout=3000)
            self.page.locator(selector).first.press(key)
            self.human_delay(500, 1000)
        except Exception as e:
            print(f"Could not press '{key}' on '{selector}': {e}")
        
    def get_text(self, selector):
        self.page.wait_for_selector(selector)
        return self.page.locator(selector).first.inner_text()
        
    def go_back(self):
        self.page.go_back()
        self.human_delay()
        
    def close_popup(self, class_or_id=""):
        # Generic closer: hit escape first
        self.page.keyboard.press("Escape")
        if class_or_id:
            try:
                self.page.locator(class_or_id).first.click(timeout=1000)
            except Exception:
                pass
        self.human_delay()
        
    def intelligent_scroll(self, pixels=500, repeats=3):
        for _ in range(repeats):
            self.page.mouse.wheel(0, pixels)
            self.human_delay(500, 1500)
            
    def load_cookies(self, cookie_file="cookies.json"):
        import json, os
        if os.path.exists(cookie_file):
            with open(cookie_file, 'r') as f:
                self.context.add_cookies(json.load(f))
                print(f"Loaded session from {cookie_file}.")
        
    def close(self):
        self.browser.close()
        self.playwright.stop()
