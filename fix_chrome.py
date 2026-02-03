#!/usr/bin/env python3
"""
Chrome/ChromeDriver troubleshooting script
"""

import subprocess
import sys
import os
import shutil

def check_chrome_installation():
    """Check if Chrome is installed"""
    print("Checking Chrome installation...")
    
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
    ]
    
    for path in chrome_paths:
        if os.path.exists(path):
            print(f"✅ Chrome found at: {path}")
            return True
    
    print("❌ Chrome not found. Please install Google Chrome browser.")
    return False

def clean_chrome_data():
    """Clean Chrome user data that might be causing issues"""
    print("Cleaning Chrome user data...")
    
    data_paths = [
        "./whatsapp_session",
        os.path.expanduser("~/AppData/Local/Google/Chrome/User Data/Default/Web Data"),
        os.path.expanduser("~/AppData/Local/Google/Chrome/User Data/Default/Cookies")
    ]
    
    for path in data_paths:
        try:
            if os.path.exists(path):
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
                print(f"✅ Cleaned: {path}")
        except Exception as e:
            print(f"⚠️ Could not clean {path}: {e}")

def test_selenium():
    """Test Selenium with different configurations"""
    print("Testing Selenium configurations...")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        
        # Test 1: Basic headless mode
        print("Test 1: Basic headless mode...")
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--remote-debugging-port=9222")
        
        try:
            driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
            driver.get("https://www.google.com")
            print("✅ Basic headless mode works")
            driver.quit()
        except Exception as e:
            print(f"❌ Basic headless mode failed: {e}")
        
        # Test 2: Non-headless mode
        print("Test 2: Non-headless mode...")
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        
        try:
            driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
            driver.get("https://www.google.com")
            print("✅ Non-headless mode works")
            driver.quit()
        except Exception as e:
            print(f"❌ Non-headless mode failed: {e}")
            
    except ImportError:
        print("❌ Selenium not installed. Run: pip install selenium webdriver-manager")
    except Exception as e:
        print(f"❌ Selenium test failed: {e}")

def install_chrome_dependencies():
    """Install Chrome dependencies"""
    print("Installing Chrome dependencies...")
    
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "selenium", "webdriver-manager"], 
                      check=True, capture_output=True)
        print("✅ Chrome dependencies updated")
    except Exception as e:
        print(f"❌ Failed to update dependencies: {e}")

def main():
    """Main troubleshooting function"""
    print("🔧 Chrome/ChromeDriver Troubleshooting")
    print("=" * 40)
    
    # Check Chrome installation
    if not check_chrome_installation():
        print("\n📝 Please install Google Chrome from: https://www.google.com/chrome/")
        return
    
    # Clean Chrome data
    clean_chrome_data()
    
    # Install/update dependencies
    install_chrome_dependencies()
    
    # Test Selenium
    test_selenium()
    
    print("\n🎯 Recommendations:")
    print("1. If Chrome tests failed, restart your computer")
    print("2. Close all Chrome windows before running the scheduler")
    print("3. Try running as administrator")
    print("4. Use the simple scheduler: python run_reminder_scheduler_simple.py")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()