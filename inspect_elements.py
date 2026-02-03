#!/usr/bin/env python3
"""
WhatsApp Element Inspector
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
import time

def main():
    print("WhatsApp Element Inspector")
    print("=" * 30)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for page to load...")
        time.sleep(10)
        
        print("Inspecting page elements...")
        
        # Try different selectors to find chats
        selectors_to_try = [
            "[data-testid='cell-frame-container']",
            "[data-testid='chat-list']", 
            "div[role='listitem']",
            "div[role='button']",
            ".x10l6tqk",  # Common WhatsApp class
            "div[title]",
            "span[title]"
        ]
        
        for selector in selectors_to_try:
            try:
                elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, selector)
                print(f"Selector '{selector}': Found {len(elements)} elements")
                
                if elements and len(elements) > 0:
                    # Show first few elements
                    for i, elem in enumerate(elements[:3]):
                        try:
                            text = elem.text[:100] if elem.text else "No text"
                            print(f"  Element {i+1}: {text}")
                        except:
                            print(f"  Element {i+1}: Could not get text")
            except Exception as e:
                print(f"Selector '{selector}': Error - {e}")
        
        print("\\nTrying to find any clickable elements...")
        
        # Look for any clickable elements
        clickable_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "*[role='button'], *[tabindex], a, button")
        print(f"Found {len(clickable_elements)} clickable elements")
        
        # Show page source snippet
        print("\\nPage source snippet:")
        try:
            page_source = whatsapp.driver.page_source
            # Find the part with chats
            if "Ai Bot" in page_source:
                start_idx = page_source.find("Ai Bot") - 200
                end_idx = start_idx + 500
                snippet = page_source[max(0, start_idx):end_idx]
                print(snippet)
        except Exception as e:
            print(f"Could not get page source: {e}")
        
        print("\\nInspection complete!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("Press Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()