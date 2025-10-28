import time, json, re
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from pathlib import Path
from datetime import datetime


def scrape_gaf_paged_uc(postal_code="10013", distance=25, max_results=100, step=10, delay=2, headless=True):
    """
    Scrape paginated GAF contractor listings using undetected-chromedriver.
    Goes through offsets (#firstResult=10, 20, 30, ...) until no listings found.
    """

    base_url = (
        f"https://www.gaf.com/en-us/roofing-contractors/residential"
        f"?postalCode={postal_code}&countryCode=us&distance={distance}"
    )

    # Data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    json_path = data_dir / "contractors.json"

    options = uc.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = uc.Chrome(options=options)
    all_contractors = []

    try:
        # Load the base page first
        print(f"🧭 Loading base page: {base_url}")
        driver.get(base_url)
        time.sleep(delay)

        page_count = 0
        while page_count * step < max_results:
            print(f"🧭 Scraping page {page_count + 1}")

            # Wait for page to load and scroll to trigger lazy loading
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);"); time.sleep(2)
            driver.execute_script("window.scrollTo(0, 0);"); time.sleep(1)
            
            # Parse with BeautifulSoup to find the contractor listing UL
            soup = BeautifulSoup(driver.page_source, "html.parser")
            
            # Find the specific UL with contractor listings
            listing_ul = soup.find("ul", class_="contractor-listing__results")
            if not listing_ul:
                print(f"⚠️ No contractor-listing__results UL found on page {page_count + 1} — stopping.")
                break
            
            # Extract contractor links from the UL
            links = []
            lis = listing_ul.find_all("li")
            print(f"Found {len(lis)} contractor listings")
            
            for li in lis:
                # Look for links within each li
                a_tags = li.find_all("a", href=True)
                for a in a_tags:
                    href = a.get("href", "")
                    if href and "/roofing-contractors/" in href:
                        links.append(href)

            # Normalize & dedupe
            seen, norm_links = set(), []
            for href in links:
                if not href: continue
                if not href.startswith("http"):
                    href = f"https://www.gaf.com{href}"
                if href in seen: continue
                seen.add(href); norm_links.append(href)

            if not norm_links:
                print(f"⚠️ No contractor links discovered on page {page_count + 1} — stopping.")
                break

            print(f"Found {len(norm_links)} contractor links on page {page_count + 1}")

            for href in norm_links:

                # Go to contractor detail page
                driver.get(href)
                time.sleep(2)
                detail_soup = BeautifulSoup(driver.page_source, "html.parser")

                name_el = detail_soup.find("h1") or detail_soup.find("h2")
                name = name_el.get_text(strip=True) if name_el else "Unknown Contractor"

                # Address from address tag
                addr_el = detail_soup.find("address")
                address = addr_el.get_text(strip=True) if addr_el else None

                # Rating from specific class
                rating = None
                rating_el = detail_soup.find(class_="rating-stars__average")
                if rating_el:
                    m = re.search(r"(\d+\.?\d*)", rating_el.get_text(strip=True))
                    if m:
                        rating = float(m.group(1))

                # Number of ratings
                rating_count = None
                count_el = detail_soup.find(class_="rating-stars__total")
                if count_el:
                    m = re.search(r"(\d+)", count_el.get_text(strip=True))
                    if m:
                        rating_count = int(m.group(1))

                # About section - find div first, then p inside it
                about_div = detail_soup.find("div", class_="rtf about-us-block__description")
                about = None
                if about_div:
                    about_p = about_div.find("p")
                    about = about_p.get_text(strip=True) if about_p else None

                # Details section
                details_el = detail_soup.find(class_="contractor-details__content")
                details = details_el.get_text(strip=True) if details_el else None

                contractor = {
                    "name": name,
                    "address": address,
                    "rating": rating,
                    "rating_count": rating_count,
                    "about": about,
                    "details": details,
                    "url": href,
                    "scraped_at": datetime.utcnow().isoformat(),
                }
                print(f"✅ {name}")
                all_contractors.append(contractor)
                time.sleep(1)

            # Try to navigate to next page by scrolling to load more results
            try:
                if page_count * step < max_results:
                    print(f"🔄 Scrolling to load more results...")
                    # Scroll to bottom to trigger lazy loading
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                    
                    # Check if more contractors loaded
                    updated_soup = BeautifulSoup(driver.page_source, "html.parser")
                    updated_ul = updated_soup.find("ul", class_="contractor-listing__results")
                    if updated_ul:
                        new_count = len(updated_ul.find_all('li'))
                        print(f"✅ Found {new_count} total listings after scroll")
                        
                        # Check if we got new contractors (not just same ones)
                        if new_count > len(norm_links):
                            print(f"✅ Loaded {new_count - len(norm_links)} new contractors")
                            page_count += 1
                        else:
                            print(f"⚠️ No new contractors loaded — stopping.")
                            break
                    else:
                        print(f"⚠️ No contractor listings found after scroll — stopping.")
                        break
                else:
                    print(f"⚠️ Reached max results limit — stopping.")
                    break
            except Exception as e:
                print(f"⚠️ Error scrolling for more results: {e} — stopping.")
                break

    finally:
        driver.quit()

    # Save all results
    with open(json_path, "w") as f:
        json.dump(all_contractors, f, indent=2)

    print(f"\n💾 Saved {len(all_contractors)} contractors → {json_path}")
    return all_contractors


if __name__ == "__main__":
    # Run in visible mode so you can see Chrome launching
    scrape_gaf_paged_uc(postal_code="10013", distance=25, max_results=20, step=10, headless=False)
