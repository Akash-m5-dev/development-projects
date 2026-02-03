#!/usr/bin/env python3
"""
Ultra Simple WhatsApp Web - Just open and keep alive
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def run_whatsapp_web():
    """Simple WhatsApp Web runner"""
    print("📱 Starting WhatsApp Web...")
    
    # Chrome options
    options = Options()
    options.add_argument("--user-data-dir=./whatsapp_session")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    
    try:
        # Start Chrome
        print("🌐 Opening Chrome...")
        driver = webdriver.Chrome(options=options)
        
        # Open WhatsApp Web
        print("📱 Loading WhatsApp Web...")
        driver.get("https://web.whatsapp.com")
        
        print("\n✅ WhatsApp Web is now open!")
        print("📱 Scan the QR code with your WhatsApp mobile app")
        print("🔄 Keep this window open to maintain the session")
        print("🛑 Press Ctrl+C to close")
        print()
        
        # Keep alive
        try:
            while True:
                time.sleep(10)
                # Check if page is still loaded
                if "WhatsApp" not in driver.title:
                    print("⚠️ WhatsApp page may have been closed")
                    break
        except KeyboardInterrupt:
            print("\n🛑 Closing WhatsApp Web...")
        
        driver.quit()
        print("✅ WhatsApp Web closed")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure Chrome browser is installed")
        print("2. Check if ChromeDriver is available")
        print("3. Try running: python fix_chrome.py")

if __name__ == "__main__":
    run_whatsapp_web()