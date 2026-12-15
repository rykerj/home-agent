import asyncio
import json
import re
from playwright.async_api import async_playwright

# Configuration
TARGET_URL = "https://www.smithsfoodanddrug.com/search?query=pampers&searchType=default_search"
CHROME_DEBUG_PORT = 9231
OUTPUT_FILE = "smiths_data_bridge.json"

async def run_bridge():
    print(f"Connecting to Chrome on port {CHROME_DEBUG_port}...")
    async with async_playwright() as p:
        try:
            # Connecting to existing Chrome instance
            browser = await p.chromium.connect_over_cdp(f"http://localhost:{CHROME_DEBUG_PORT}")
            context = browser.contexts[0]
            page = await context.new_page()
            
            print(f"Navigating to {TARGET_URL}...")
            await page.goto(TARGET_URL, wait_until="networkidle")
            
            # Handle cookie banners if they appear
            print("Handling potential overlays...")
            await page.mouse.click(500, 500) # Click in the middle to clear any unclickable overlays
            await asyncio.sleep(2)

            print("Extracting product data...")
            # Advanced extraction via JS
            products = await page.evaluate('''() => {
                const items = document.querySelectorAll('li, [class*="product"], [class*="item"]');
                const results = [];
                items.forEach(item => {
                    const nameEl = item.querySelector('h2, h3, [class*="title"], [class*="name"]');
                    const priceEl = item.querySelector('[class*="price"], [class*="amount"], .price');
                    if (nameEl && priceEl) {
                        const name = nameEl.innerText.trim();
                        const price = priceEl.innerText.trim();
                        const text = item.innerText;
                        const countMatch = text.match(/(\d+)\s*(count|ct|pack)/i);
                        results.push({
                            name: name,
                            price: price,
                            count: countMatch ? countMatch[1] : "1"
                        });
                    }
                });
                return results;
            }''');

            print(f"Successfully extracted {len(products)} products.")
            
            with open(OUTPUT_FILE, 'w') as f:
                json.dump(products, f, indent=2)
            print(f"Data saved to {OUTPUT_FILE}")
            
            await browser.close()
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(run_bridge())
