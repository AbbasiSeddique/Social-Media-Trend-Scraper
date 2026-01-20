import json
import time
import random
from playwright.sync_api import sync_playwright

def extract_comments_from_post(page, url):
    print(f"Navigating to {url}...")
    try:
        page.goto(url, wait_until="domcontentloaded")
        time.sleep(3) # Initial load wait

        # Scroll logic
        last_height = page.evaluate("document.body.scrollHeight")
        scrolls = 0
        while scrolls < 5:
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            time.sleep(random.uniform(1.5, 3))
            new_height = page.evaluate("document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            scrolls += 1
            
            # Check if we have enough comments loaded
            count = page.locator('shreddit-comment[depth="0"]').count()
            if count >= 30: # Fetch a bit more than 20 to be safe
                break

        # Extract comments
        # Find all content divs first, then check depth
        content_divs = page.locator('div[id*="-post-rtjson-content"]').all()
        
        extracted_count = 0
        comments = []
        
        for content_div in content_divs:
            if extracted_count >= 20: # Limit 20-50
                break
                
            try:
                # Check for top-level status
                # Modern Reddit uses shreddit-comment with depth, Old Reddit might just use class structure
                # We prioritize shreddit-comment check
                is_top_level = content_div.evaluate("""el => {
                    const comment = el.closest('shreddit-comment');
                    if (comment) {
                        return comment.getAttribute('depth') === '0';
                    }
                    // Fallback for non-shreddit structure: assume yes if we can't determine otherwise
                    // or checking for checking specific class hierarchies could be done here.
                    return true; 
                }""")
                
                if not is_top_level:
                    continue

                text = content_div.inner_text().strip()
                
                # Filter removed/deleted
                if "[removed]" in text or "[deleted]" in text or not text:
                    continue

                # Extract ID
                div_id = content_div.get_attribute("id")
                comment_id = "unknown"
                if div_id:
                    # Example: "t1_k6h53-post-rtjson-content" -> "t1_k6h53"
                    parts = div_id.split("-post-rtjson-content")
                    if parts:
                        comment_id = parts[0]
                
                comments.append({
                    "comment_id": comment_id,
                    "text": text
                })
                extracted_count += 1
                
            except Exception as e:
                print(f"Error extracting comment: {e}")
                continue
                
        return comments

    except Exception as e:
        print(f"Failed to load or extract from {url}: {e}")
        return []

def main():
    # Input provided by Agent 2 (Mocked)
    input_posts = [
        # "https://www.reddit.com/r/AskReddit/comments/1xhdsq/what_is_the_coolest_website_youve_visited_that/"
    ]
    
    # If no inputs, maybe warn or use a default for demo?
    # For now, we leave it empty to be populated by the user/agent.
    if not input_posts:
        print("No input posts provided in 'input_posts'. Please add URLs.")
        return

    results = []

    with sync_playwright() as p:
        # Match debug script config
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        )
        page = context.new_page()

        for url in input_posts:
            try:
                comments = extract_comments_from_post(page, url)
                # Parse post ID from URL roughly for now, or extract from page
                post_id = url.split("/comments/")[1].split("/")[0] if "/comments/" in url else "unknown"
                
                results.append({
                    "post_id": post_id,
                    "comments": comments
                })
                
                # Random wait between posts
                time.sleep(random.uniform(2, 5))
                
            except Exception as e:
                print(f"Error scraping {url}: {e}")

        browser.close()

    # Save results
    with open("output_comments.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Scraping completed. Saved to output_comments.json")

if __name__ == "__main__":
    main()
