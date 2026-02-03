#!/usr/bin/env python3
"""
Advanced WhatsApp Debug Script - Find ALL elements
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    print("🔧 Advanced WhatsApp Debug Test")
    print("=" * 50)
    
    # Setup Chrome
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    session_dir = Path("./whatsapp_session")
    session_dir.mkdir(exist_ok=True)
    chrome_options.add_argument(f"--user-data-dir={session_dir.absolute()}")
    
    try:
        chromedriver_path = Path("./drivers/chromedriver.exe")
        if chromedriver_path.exists():
            service = Service(executable_path=str(chromedriver_path.absolute()))
            driver = webdriver.Chrome(service=service, options=chrome_options)
        else:
            driver = webdriver.Chrome(options=chrome_options)
        
        print("✅ Chrome started")
        
        # Open WhatsApp
        driver.get("https://web.whatsapp.com")
        print("🌐 WhatsApp Web opened")
        
        # Wait for login
        input("📱 Please scan QR code, OPEN A CHAT, and press Enter when ready...")
        
        print("🔍 Analyzing ALL elements...")
        
        # Try many different selectors
        selectors_to_try = [
            "[data-testid='conversation-compose-box-input']",
            "[data-testid='compose-box-input']",
            "[data-testid='msg-input']",
            "div[contenteditable='true']",
            "div[contenteditable='true'][role='textbox']",
            "div[contenteditable='true'][data-tab='10']",
            "div[contenteditable='true'][data-tab='1']",
            ".selectable-text[contenteditable='true']",
            "[role='textbox']",
            "[placeholder*='message']",
            "[placeholder*='Message']",
            "[aria-label*='message']",
            "[aria-label*='Message']",
            "input[type='text']",
            "textarea",
            "div[spellcheck='true']",
            "div[data-lexical-editor='true']",
            "div[class*='compose']",
            "div[class*='input']",
            "div[class*='message']"
        ]
        
        print(f"\n🔍 Testing {len(selectors_to_try)} different selectors...")
        
        found_elements = []
        
        for i, selector in enumerate(selectors_to_try):
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"✅ Selector #{i+1}: '{selector}' found {len(elements)} elements")
                    found_elements.append((selector, elements))
                else:
                    print(f"❌ Selector #{i+1}: '{selector}' found 0 elements")
            except Exception as e:
                print(f"⚠️ Selector #{i+1}: '{selector}' error: {e}")
        
        print(f"\n📊 SUMMARY: Found {len(found_elements)} working selectors")
        
        if found_elements:
            print("\n🎯 WORKING SELECTORS:")
            for selector, elements in found_elements:
                print(f"   ✅ {selector} ({len(elements)} elements)")
                
                # Show details of first element
                if elements:
                    elem = elements[0]
                    try:
                        tag = elem.tag_name
                        classes = elem.get_attribute("class")
                        data_testid = elem.get_attribute("data-testid")
                        role = elem.get_attribute("role")
                        placeholder = elem.get_attribute("placeholder")
                        aria_label = elem.get_attribute("aria-label")
                        
                        print(f"      📝 <{tag}> class='{classes}'")
                        if data_testid:
                            print(f"      📝 data-testid='{data_testid}'")
                        if role:
                            print(f"      📝 role='{role}'")
                        if placeholder:
                            print(f"      📝 placeholder='{placeholder}'")
                        if aria_label:
                            print(f"      📝 aria-label='{aria_label}'")
                        print()
                    except Exception as e:
                        print(f"      ⚠️ Error getting details: {e}")
        else:
            print("\n❌ NO WORKING SELECTORS FOUND!")
            print("🔍 Let's check what elements ARE available...")
            
            # Show all contenteditable elements
            all_editable = driver.find_elements(By.CSS_SELECTOR, "[contenteditable]")
            print(f"📝 Found {len(all_editable)} contenteditable elements:")
            
            for i, elem in enumerate(all_editable[:10]):  # Show first 10
                try:
                    tag = elem.tag_name
                    classes = elem.get_attribute("class")
                    data_testid = elem.get_attribute("data-testid")
                    print(f"   {i+1}. <{tag}> class='{classes}' data-testid='{data_testid}'")
                except:
                    print(f"   {i+1}. Error reading element")
        
        print("\n✅ Debug analysis completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        input("Press Enter to close...")
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()