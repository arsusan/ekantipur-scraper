import json
from playwright.sync_api import sync_playwright

def scrape_ekantipur():
    with sync_playwright() as p:
        # Increase slow_mo to 500ms so we can see what is happening
        browser = p.chromium.launch(headless=False, slow_mo=500) 
        context = browser.new_context()
        # Set a global timeout of 60 seconds
        page = context.new_page()
        page.set_default_timeout(60000) 

        results = {
            "entertainment_news": [],
            "cartoon_of_the_day": {}
        }

        try:
            print("Navigating to home page...")
            # Change: use 'domcontentloaded' to bypass slow ads
            page.goto("https://ekantipur.com", wait_until="domcontentloaded")

            print("Navigating to Entertainment...")
            # Use the link text identified in Phase 2 [cite: 171]
            page.get_by_role("link", name="मनोरञ्जन").click()
            
            # Wait for the article containers to actually appear
            page.wait_for_selector("article.normal", timeout=30000)
            
            # Extract top 5 articles 
            articles = page.locator("article.normal").all()[:5]
            
            for article in articles:
                article.scroll_into_view_if_needed()
                
                # Use try/except inside the loop for robustness 
                try:
                    title = article.locator("h2 a").inner_text()
                    # Use get_attribute for full image URLs 
                    image_url = article.locator("div.image img").get_attribute("src")
                    
                    # Author handles null if not found 
                    author_el = article.locator("div.author")
                    author = author_el.inner_text().strip() if author_el.count() > 0 else None

                    results["entertainment_news"].append({
                        "title": title,
                        "image_url": image_url,
                        "category": "मनोरञ्जन",
                        "author": author
                    })
                except Exception:
                    continue

            # Cartoon of the Day 
            print("Returning home for Cartoon...")
            page.goto("https://ekantipur.com", wait_until="domcontentloaded")
            
            cartoon_sec = page.locator("div.cartoon-section")
            if cartoon_sec.count() > 0:
                img_url = cartoon_sec.locator("div.cartoon-img img").get_attribute("src")
                caption = cartoon_sec.locator("p.cartoon-caption").inner_text()
                
                parts = caption.split("-")
                results["cartoon_of_the_day"] = {
                    "title": parts[0].strip() if len(parts) > 0 else caption,
                    "image_url": img_url,
                    "author": parts[1].strip() if len(parts) > 1 else None
                }

            # Save with ensure_ascii=False for Nepali script
            with open("output.json", "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=4)
            
            print("Success! Check output.json")

        except Exception as e:
            print(f"Error: {e}")
            page.screenshot(path="error_debug.png") 
        finally:
            browser.close()

if __name__ == "__main__":
    scrape_ekantipur()