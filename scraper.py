import sys
import json
import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime

def scrape_reddit(keyword):
    results = []
    seen_ids = set()
    
    print("Launching Undetected Chrome...", file=sys.stderr)
    options = uc.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    # options.add_argument("--headless") # Headless often detected, keeping visible
    
    driver = uc.Chrome(options=options)
    
    try:
        url = f"https://www.reddit.com/search/?q={keyword}&type=posts&t=hour"
        print(f"Navigating to {url}...", file=sys.stderr)
        driver.get(url)
        
        # 1. Anti-Bot / CAPTCHA Check
        time.sleep(5)
        
        # Look for iframes or specific text
        page_source = driver.page_source.lower()
        if "verify you are human" in page_source or "challenge-container" in page_source:
             print("⚠️ Potential Challenge Detected!", file=sys.stderr)
             # Try to find checkbox in main content or iframes
             try:
                 # Check main content first
                 frames = driver.find_elements(By.TAG_NAME, "iframe")
                 for frame in frames:
                     try:
                         driver.switch_to.frame(frame)
                         checkbox = driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
                         if checkbox:
                             print("Found checkbox in iframe! Clicking...", file=sys.stderr)
                             checkbox[0].click()
                             time.sleep(5)
                         driver.switch_to.default_content()
                     except:
                         driver.switch_to.default_content()
             except: pass

        # 2. Scroll
        print("Scrolling...", file=sys.stderr)
        for _ in range(3):
            driver.execute_script(f"window.scrollBy(0, {random.randint(400, 800)});")
            time.sleep(random.uniform(1.5, 3.0))
            
        # 3. Extract Data
        print("Extracting posts...", file=sys.stderr)
        
        # Wait for elements
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "shreddit-post"))
            )
        except:
            print("Timeout waiting for shreddit-posts.", file=sys.stderr)

        posts = driver.find_elements(By.TAG_NAME, "shreddit-post")
        print(f"Found {len(posts)} posts.", file=sys.stderr)
        
        for post in posts:
            if len(results) >= 10: break
            
            try:
                # Selenium requires get_attribute for web components
                post_id = post.get_attribute('id') or post.get_attribute('thing-id')
                if not post_id: continue
                if '_' in post_id: post_id = post_id.split('_')[1]
                if post_id in seen_ids: continue
                
                title = post.get_attribute('post-title')
                subreddit = post.get_attribute('subreddit-prefixed-name')
                author = post.get_attribute('author')
                score = post.get_attribute('score') or 0
                comment_count = post.get_attribute('comment-count') or 0
                
                if subreddit and post_id:
                     sub_clean = subreddit.replace('r/', '') if subreddit else 'reddit'
                     full_url = f"https://www.reddit.com/r/{sub_clean}/comments/{post_id}/"
                else:
                    full_url = ""
                
                if not title:
                     # fallback to title attribute or inner text if simple attribute fails
                     title = "Untitled Post"

                item = {
                    "post_id": post_id,
                    "title": title,
                    "url": full_url,
                    "subreddit": subreddit.replace('r/', '') if subreddit else "reddit",
                    "author": author.replace('u/', '') if author else "users",
                    "score": int(score) if score else 0,
                    "comment_count": int(comment_count) if comment_count else 0,
                    "created_utc": datetime.utcnow().isoformat()
                }
                
                results.append(item)
                seen_ids.add(post_id)
                
            except Exception as e:
                print(f"Error parsing post: {e}", file=sys.stderr)
                continue

    except Exception as e:
        print(f"Scraper Error: {e}", file=sys.stderr)
        
    finally:
        driver.quit()
        
    return results

if __name__ == "__main__":
    keyword = "apple"
    if len(sys.argv) > 1:
        keyword = sys.argv[1]
    data = scrape_reddit(keyword)
    print(json.dumps(data))
