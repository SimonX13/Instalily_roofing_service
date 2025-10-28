import asyncio
import json
import time
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime
import re

async def scrape_gaf_with_playwright(postal_code="10013", distance=25, max_results=100, delay=2):
    """
    Scrape GAF contractor listings using Playwright with auto-next page functionality.
    More robust than undetected-chromedriver approach.
    """
    
    base_url = (
        f"https://www.gaf.com/en-us/roofing-contractors/residential"
        f"?postalCode={postal_code}&countryCode=us&distance={distance}"
    )

    # Data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    json_path = data_dir / "contractors.json"

    all_contractors = []

    async with async_playwright() as p:
        # Launch browser with stealth settings
        browser = await p.chromium.launch(
            headless=False,  # Set to True for headless mode
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = await context.new_page()

        try:
            print(f"🚀 Starting Playwright scraping: {base_url}")
            
            # Load the base page with timeout
            try:
                await page.goto(base_url, wait_until='domcontentloaded', timeout=30000)
                await asyncio.sleep(delay)
            except Exception as e:
                print(f"❌ Failed to load base page: {e}")
                return []

            page_count = 0
            contractors_scraped = 0

            while contractors_scraped < max_results:
                page_count += 1
                print(f"\n📄 Scraping page {page_count}")

                # Wait for contractor listings to load
                try:
                    await page.wait_for_selector('ul.contractor-listing__results', timeout=15000)
                except:
                    print("⚠️ Contractor listings not found, trying to scroll...")
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await asyncio.sleep(3)
                    await page.evaluate("window.scrollTo(0, 0)")
                    await asyncio.sleep(2)

                # Get page content
                content = await page.content()
                soup = BeautifulSoup(content, "html.parser")

                # Find contractor listings
                listing_ul = soup.find("ul", class_="contractor-listing__results")
                if not listing_ul:
                    print(f"⚠️ No contractor listings found on page {page_count}")
                    break

                # Extract contractor links
                links = []
                lis = listing_ul.find_all("li")
                print(f"Found {len(lis)} contractor listings on page {page_count}")

                for li in lis:
                    a_tags = li.find_all("a", href=True)
                    for a in a_tags:
                        href = a.get("href", "")
                        if href and "/roofing-contractors/" in href:
                            links.append(href)

                # Normalize and dedupe links
                seen, norm_links = set(), []
                for href in links:
                    if not href:
                        continue
                    if not href.startswith("http"):
                        href = f"https://www.gaf.com{href}"
                    if href in seen:
                        continue
                    seen.add(href)
                    norm_links.append(href)

                if not norm_links:
                    print(f"⚠️ No contractor links found on page {page_count}")
                    break

                print(f"Processing {len(norm_links)} contractor links...")

                # Scrape each contractor
                for i, href in enumerate(norm_links):
                    if contractors_scraped >= max_results:
                        break

                    try:
                        print(f"  📋 Scraping contractor {contractors_scraped + 1}/{max_results}: {href}")
                        
                        # Navigate to contractor page with timeout
                        try:
                            await page.goto(href, wait_until='domcontentloaded', timeout=15000)
                            await asyncio.sleep(2)  # Give page time to load
                        except Exception as nav_error:
                            print(f"    ⚠️ Navigation timeout for {href}: {nav_error}")
                            continue

                        # Get contractor page content
                        try:
                            contractor_content = await page.content()
                            contractor_soup = BeautifulSoup(contractor_content, "html.parser")
                        except Exception as content_error:
                            print(f"    ⚠️ Failed to get page content: {content_error}")
                            continue

                        # Extract contractor data
                        contractor = await extract_contractor_data(contractor_soup, href)
                        
                        if contractor and contractor.get('name'):
                            all_contractors.append(contractor)
                            contractors_scraped += 1
                            print(f"    ✅ {contractor['name']}")
                        else:
                            print(f"    ⚠️ Failed to extract contractor data")

                    except Exception as e:
                        print(f"    ❌ Error scraping contractor: {e}")
                        continue

                # Try to go to next page by clicking page number
                if contractors_scraped < max_results:
                    contractors_before = contractors_scraped
                    next_page_num = page_count + 1
                    
                    # Debug: Check what pagination elements are available
                    print(f"🔍 Debugging pagination elements on page {page_count}...")
                    try:
                        pagination_ul = await page.query_selector('ul.pagination')
                        if pagination_ul:
                            pagination_html = await pagination_ul.inner_html()
                            print(f"📋 Pagination HTML: {pagination_html}")
                            
                            # Check all page buttons
                            page_buttons = await page.query_selector_all('ul.pagination button.pagination__page')
                            print(f"📊 Found {len(page_buttons)} page buttons")
                            for i, btn in enumerate(page_buttons):
                                text = await btn.inner_text()
                                print(f"  Button {i+1}: '{text}'")
                        else:
                            print("❌ No pagination UL found")
                    except Exception as e:
                        print(f"⚠️ Error debugging pagination: {e}")
                    
                    print(f"🔄 Attempting to click page {next_page_num}")
                    page_clicked = await click_page_number(page, next_page_num)
                    
                    if not page_clicked:
                        print(f"⚠️ Could not click page {next_page_num} - stopping pagination")
                        break
                    
                    # Scroll to trigger any lazy loading
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await asyncio.sleep(2)
                    await page.evaluate("window.scrollTo(0, 0)")
                    await asyncio.sleep(1)
                    
                    # Verify we have more contractors by checking the page again
                    try:
                        await page.wait_for_selector('ul.contractor-listing__results', timeout=5000)
                        content_check = await page.content()
                        soup_check = BeautifulSoup(content_check, "html.parser")
                        listing_ul_check = soup_check.find("ul", class_="contractor-listing__results")
                        
                        if listing_ul_check:
                            lis_check = listing_ul_check.find_all("li")
                            print(f"📊 After clicking page {next_page_num}: Found {len(lis_check)} total listings")
                            
                            # If we didn't get more contractors, stop
                            if len(lis_check) <= len(norm_links):
                                print("⚠️ No new contractors loaded after pagination - stopping")
                                break
                        else:
                            print("⚠️ Could not verify contractor listings after pagination")
                    except Exception as e:
                        print(f"⚠️ Error verifying pagination: {e}")
                        break

        except Exception as e:
            print(f"❌ Error during scraping: {e}")
        
        finally:
            await browser.close()

    # Save all results
    with open(json_path, "w") as f:
        json.dump(all_contractors, f, indent=2)

    print(f"\n💾 Saved {len(all_contractors)} contractors → {json_path}")
    return all_contractors

async def extract_contractor_data(soup, url):
    """Extract contractor data from BeautifulSoup object"""
    try:
        # Name
        name_el = soup.find("h1") or soup.find("h2")
        name = name_el.get_text(strip=True) if name_el else "Unknown Contractor"

        # Address from address tag
        addr_el = soup.find("address")
        address = addr_el.get_text(strip=True) if addr_el else None

        # Rating from specific class
        rating = None
        rating_el = soup.find(class_="rating-stars__average")
        if rating_el:
            m = re.search(r"(\d+\.?\d*)", rating_el.get_text(strip=True))
            if m:
                rating = float(m.group(1))

        # Number of ratings
        rating_count = None
        count_el = soup.find(class_="rating-stars__total")
        if count_el:
            m = re.search(r"(\d+)", count_el.get_text(strip=True))
            if m:
                rating_count = int(m.group(1))

        # About section - find div first, then p inside it
        about_div = soup.find("div", class_="rtf about-us-block__description")
        about = None
        if about_div:
            about_p = about_div.find("p")
            about = about_p.get_text(strip=True) if about_p else None

        # Details section
        details_el = soup.find(class_="contractor-details__content")
        details = details_el.get_text(strip=True) if details_el else None

        contractor = {
            "name": name,
            "address": address,
            "rating": rating,
            "rating_count": rating_count,
            "about": about,
            "details": details,
            "url": url,
            "scraped_at": datetime.utcnow().isoformat(),
        }

        return contractor

    except Exception as e:
        print(f"❌ Error extracting contractor data: {e}")
        return None

async def click_page_number(page, page_number):
    """Click on a specific page number in pagination"""
    try:
        # First check if pagination exists at all
        pagination_exists = await page.query_selector('ul.pagination')
        if not pagination_exists:
            print(f"❌ No pagination found - likely only {page_number-1} page(s) of results")
            return False
        
        # If pagination exists, try to find the page button
        page_button = None
        selectors = [
            f'button[class*="pagination__page"][value="{page_number}"]',           # ✅ Handles space in class
            f'button[class*="pagination__page"][aria-label="{page_number}"]',     # ✅ Handles space in class
            f'ul.pagination button[class*="pagination__page"][value="{page_number}"]', # ✅ Full path with value
            f'ul.pagination button[class*="pagination__page"][aria-label="{page_number}"]', # ✅ Full path with aria-label
            f'button[class*="pagination__page"]:has-text("{page_number}")',        # ✅ Text content fallback
            f'ul.pagination li button[class*="pagination__page"]:has-text("{page_number}")', # ✅ Full structure with text
        ]
        
        for selector in selectors:
            try:
                page_button = await page.query_selector(selector)
                if page_button:
                    print(f"✅ Found page {page_number} button with selector: {selector}")
                    break
                else:
                    print(f"❌ No button found with selector: {selector}")
            except Exception as e:
                print(f"❌ Error with selector {selector}: {e}")
                continue
        
        if page_button:
            # Check if button is disabled
            is_disabled = await page_button.get_attribute('disabled')
            print(f"Page {page_number} button disabled state: {is_disabled}")
            
            if is_disabled:
                print(f"❌ Page {page_number} button is disabled")
                return False
            
            # Click the button
            print(f"🔄 Clicking page {page_number}...")
            await page_button.click()
            await asyncio.sleep(3)
            
            # Wait for page to load
            try:
                await page.wait_for_load_state('domcontentloaded', timeout=10000)
                print(f"✅ Successfully clicked page {page_number}")
                return True
            except Exception as e:
                print(f"⚠️ Page load timeout after clicking page {page_number}: {e}")
                return True  # Assume it worked
        else:
            print(f"❌ Page {page_number} button not found")
            return False
            
    except Exception as e:
        print(f"❌ Error clicking page {page_number}: {e}")
        return False

async def main():
    """Main function to run the scraper"""
    print("🚀 GAF Contractor Scraper with Playwright")
    print("=" * 50)
    
    contractors = await scrape_gaf_with_playwright(
        postal_code="10013",
        distance=25,
        max_results=100,  # Adjust as needed
        delay=2
    )
    
    print(f"\n✅ Scraping completed! Found {len(contractors)} contractors")

if __name__ == "__main__":
    asyncio.run(main())
