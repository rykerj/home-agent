import asyncio
import json
import re
import argparse
from urllib.parse import quote
from playwright.async_api import async_playwright

# Configuration
CHROME_DEBUG_PORT = 9231
DEFAULT_QUERY = "pampers"
DEFAULT_OUTPUT = "smiths_data_bridge.json"

async def run_bridge(query, output_file):
    url = f"https://www.smithsfoodanddrug.com/search?query={quote(query)}&searchType=default_search"
    print(f"Connecting to Chrome on port {CHROME_DEBUG_PORT}...")
    print(f"Navigating to: {url}")
    
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp(f"http://localhost:{CHROME_DEBUG_PORT}")
            context = browser.contexts[0]
            page = await context.new_page()
            
            await page.goto(url, wait_until="networkidle")
            await asyncio.sleep(5) # Wait for JS execution/rendering

            # Handle common cookie/privacy overlays
            print("Checking for overlays...")
            accept_js = """
            (() => {
                const targetTexts = ["Accept", "Accept All", "Agree", "Allow", "OK", "I Accept"];
                const buttons = Array.from(document.querySelectorAll('button, a, div[role="button"]'));
                for (let btn of buttons) {
                    if (targetTexts.includes(btn.innerText.trim())) {
                        btn.click();
                        return btn.innerText.trim();
                    }
                }
                return null;
            })()
            """
            cleared = await page.evaluate(accept_js)
            if cleared:
                print(f"Cleared overlay: {cleared}")
                await asyncio.sleep(2)

            print("Extracting product data...")
            # Robust extraction using JS
            products = await page.evaluate('''() => {
                const results = [];
                const items = document.querySelectorAll('li, [class*="product"], [class*="item"], [data-testid="product-card"]');
                
                items.forEach(item => {
                    const nameEl = item.querySelector('h2, h3, [class*="title"], [class*="name"]');
                    const priceEl = item.querySelector('[class*="price"], [class*="amount"], .price');
                    
                    if (nameEl && priceEl) {
                        const name = nameEl.innerText.trim();
                        const price = priceEl.innerText.trim();
                        const text = item.innerText;
                        const countMatch = text.match(/(\d+)\s*(count|ct|pack)/i);
                        const count = countMatch ? countMatch[1] : "1";
                        
                        if (name.length > 2) {
                            results.push({ name, price, count });
                        }
                    }
                });
                return results;
            }''');

            if not products:
                print("Warning: No products found. The site might be blocking the connection or the query yielded no results.")
                return

            with open(output_file, 'w') as f:
                json.dump(products, f, indent=2)
            print(f"Success! {len(products)} items saved to {output_file}")

        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smith's Product Scraper Bridge")
    parser.add_argument("--query", type=str, default=DEFAULT_QUERY, help=f"Search query (default: {DEFAULT_QUERY})")
    parser.add_argument("--output", type=str, default=DEFAULT_OUTPUT, help=f"Output JSON file (default: {DEFAULT_OUTPUT})")
    args = parser.parse_args()
    
    asyncio.run(run_bridge(args.query, args.output))
