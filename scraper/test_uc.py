import time
import undetected_chromedriver as uc

def test_uc_launch():
    """Test if undetected-chromedriver can launch Chrome"""
    print("Testing undetected-chromedriver...")
    
    try:
        # Test headless mode
        print("1. Testing headless mode...")
        options = uc.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = uc.Chrome(options=options)
        print("✅ Chrome launched in headless mode")
        
        driver.get("https://www.google.com")
        print(f"✅ Page loaded: {driver.title}")
        driver.quit()
        print("✅ Chrome closed")
        
        # Test visible mode
        print("\n2. Testing visible mode...")
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = uc.Chrome(options=options)
        print("✅ Chrome launched in visible mode")
        
        driver.get("https://www.google.com")
        print(f"✅ Page loaded: {driver.title}")
        time.sleep(3)  # Keep open for 3 seconds so you can see it
        driver.quit()
        print("✅ Chrome closed")
        
        print("\n🎉 undetected-chromedriver is working correctly!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_uc_launch()
