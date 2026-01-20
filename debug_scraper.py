from playwright.sync_api import sync_playwright
import time

def debug():
    with sync_playwright() as p:
        print("Launching browser...")
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
        
        url = "https://www.reddit.com/r/AskReddit/comments/1xhdsq/what_is_the_coolest_website_youve_visited_that/"
        print(f"Going to {url}")
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(5)
        
        title = page.title()
        print(f"Page Title: {title}")
        
        shreddit_count = page.locator('shreddit-comment').count()
        print(f"Total shreddit-comment count: {shreddit_count}")
        
        depth_0_count = page.locator('shreddit-comment[depth="0"]').count()
        print(f"shreddit-comment[depth='0'] count: {depth_0_count}")
        
        rtjson_count = page.locator('div[id*="-post-rtjson-content"]').count()
        print(f"rtjson div count: {rtjson_count}")
        
        if shreddit_count > 0:
            html = page.locator('shreddit-comment').first.evaluate("el => el.outerHTML")
            print(f"First shreddit-comment HTML: {html[:500]}...") # truncate
            
        if rtjson_count > 0:
            div_html = page.locator('div[id*="-post-rtjson-content"]').first.evaluate("el => el.outerHTML")
            print(f"First rtjson div HTML: {div_html[:500]}...")
            
            # Check parent of rtjson
            parent_html = page.locator('div[id*="-post-rtjson-content"]').first.locator('..').evaluate("el => el.outerHTML")
            print(f"Parent of rtjson HTML: {parent_html[:500]}...")

        browser.close()

if __name__ == "__main__":
    debug()
