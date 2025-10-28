import time
import undetected_chromedriver as uc
from bs4 import BeautifulSoup

def inspect_gaf_dom(postal_code="10013", distance=25, headless=False):
    """Inspect the actual DOM structure of GAF contractor listings"""
    
    base_url = f"https://www.gaf.com/en-us/roofing-contractors/residential?postalCode={postal_code}&countryCode=us&distance={distance}"
    
    options = uc.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    driver = uc.Chrome(options=options)
    
    try:
        print(f"🔍 Inspecting: {base_url}")
        driver.get(base_url)
        time.sleep(5)  # Wait for page to load
        
        # Scroll to trigger any lazy loading
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        driver.execute_script("window.scrollTo(0, 0);")
        time.sleep(2)
        
        # Get page info
        print(f"Page title: {driver.title}")
        print(f"Current URL: {driver.current_url}")
        print(f"Page source length: {len(driver.page_source)}")
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        print("\n=== DOM STRUCTURE ANALYSIS ===")
        
        # Count different elements
        print(f"Total divs: {len(soup.find_all('div'))}")
        print(f"Total ul elements: {len(soup.find_all('ul'))}")
        print(f"Total li elements: {len(soup.find_all('li'))}")
        print(f"Total anchor elements: {len(soup.find_all('a'))}")
        print(f"Total script elements: {len(soup.find_all('script'))}")
        
        # Look for contractor-related text
        page_text = soup.get_text().lower()
        if "contractor" in page_text:
            print("✅ Found 'contractor' text in page")
        else:
            print("❌ No 'contractor' text found")
            
        if "roofing" in page_text:
            print("✅ Found 'roofing' text in page")
        else:
            print("❌ No 'roofing' text found")
        
        # Check for specific classes
        print("\n=== LOOKING FOR SPECIFIC CLASSES ===")
        contractor_classes = [
            "contractor-listing__results",
            "contractor-listing",
            "contractor-results",
            "results",
            "listing",
            "contractor"
        ]
        
        for class_name in contractor_classes:
            elements = soup.find_all(class_=class_name)
            if elements:
                print(f"✅ Found {len(elements)} elements with class '{class_name}'")
                for i, el in enumerate(elements[:3]):  # Show first 3
                    print(f"  Element {i+1}: {el.name} - {str(el)[:100]}...")
            else:
                print(f"❌ No elements with class '{class_name}'")
        
        # Look for any ul with li elements
        print("\n=== UL ANALYSIS ===")
        all_uls = soup.find_all("ul")
        for i, ul in enumerate(all_uls):
            lis = ul.find_all("li")
            print(f"UL {i+1}: {len(lis)} li elements")
            if lis:
                print(f"  Classes: {ul.get('class', 'no-class')}")
                print(f"  First li: {str(lis[0])[:150]}...")
                
                # Check for links in this ul
                links = []
                for li in lis:
                    a_tags = li.find_all("a", href=True)
                    for a in a_tags:
                        href = a.get("href", "")
                        if href:
                            links.append(href)
                
                if links:
                    print(f"  Found {len(links)} links in this ul:")
                    for link in links[:3]:  # Show first 3 links
                        print(f"    {link}")
        
        # Look for any links containing "roofing-contractors"
        print("\n=== CONTRACTOR LINKS ANALYSIS ===")
        contractor_links = soup.find_all("a", href=lambda x: x and "roofing-contractors" in x)
        print(f"Found {len(contractor_links)} links containing 'roofing-contractors'")
        
        for i, link in enumerate(contractor_links[:5]):  # Show first 5
            href = link.get("href", "")
            text = link.get_text(strip=True)
            print(f"Link {i+1}: {href}")
            print(f"  Text: {text}")
            print(f"  Parent: {link.parent.name if link.parent else 'None'}")
        
        # Save HTML to file for manual inspection
        with open("gaf_page_source.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print(f"\n💾 Saved full HTML to: gaf_page_source.html")
        
        # Save a simplified version showing structure
        with open("gaf_structure.txt", "w", encoding="utf-8") as f:
            f.write("=== PAGE STRUCTURE ===\n")
            f.write(f"Title: {driver.title}\n")
            f.write(f"URL: {driver.current_url}\n\n")
            
            f.write("=== ELEMENT COUNTS ===\n")
            f.write(f"divs: {len(soup.find_all('div'))}\n")
            f.write(f"uls: {len(soup.find_all('ul'))}\n")
            f.write(f"lis: {len(soup.find_all('li'))}\n")
            f.write(f"anchors: {len(soup.find_all('a'))}\n\n")
            
            f.write("=== ALL UL ELEMENTS ===\n")
            for i, ul in enumerate(soup.find_all("ul")):
                f.write(f"UL {i+1}: classes={ul.get('class', 'no-class')}\n")
                f.write(f"  {str(ul)[:200]}...\n\n")
        
        print(f"💾 Saved structure analysis to: gaf_structure.txt")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    inspect_gaf_dom(headless=False)  # Set to True to run headless
