from openclaw import OpenClaw

def run_sandbox():
    print("Initializing OpenClaw Sandbox Environment...")
    # Open headless to avoid popping up a browser visibly unless needed
    # (set headless=False to watch the magic happen later)
    claw = OpenClaw(headless=True)
    
    try:
        print("Navigating to Wikipedia...")
        claw.goto("https://en.wikipedia.org/wiki/Main_Page")
        
        search_term = "Autonomous agent"
        print(f"Searching for '{search_term}'...")
        
        # In Wikipedia, the search input name is 'search'
        claw.type_text('input[name="search"]', search_term)
        # Press Enter instead of clicking to submit the search
        claw.press('input[name="search"]', 'Enter')
        
        print("Extracting the first paragraph...")
        # Wait for the results to load by looking at the content div
        content_selector = '#mw-content-text .mw-parser-output > p:not(.mw-empty-elt)'
        claw.page.wait_for_selector(content_selector)
        
        paragraphs = claw.page.locator(content_selector).all()
        
        first_paragraph = None
        for p in paragraphs:
            text = p.inner_text().strip()
            if text:
                first_paragraph = text
                break
                
        print("\n--- Extracted Paragraph ---")
        print(first_paragraph)
        print("---------------------------\n")
        print("✅ Phase 1 Sandbox Test: Completed successfully!")
        
    except Exception as e:
        print(f"❌ Error occurred: {e}")
    finally:
        claw.close()

if __name__ == "__main__":
    run_sandbox()
