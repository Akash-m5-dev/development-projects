#!/usr/bin/env python3
"""
Simple WhatsApp Connection Debug
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
import time

def main():
    print("WhatsApp Connection Debug")
    print("=" * 30)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening Chrome...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Chrome opened. Now checking page elements...")
        
        for i in range(120):  # 10 minutes
            try:
                # Check what's on the page
                page_title = whatsapp.driver.title
                print(f"Page title: {page_title}")
                
                # Check for QR code
                qr_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-ref]")
                if qr_elements:
                    print("QR CODE FOUND - Please scan it now!")
                
                # Check for chat list (means logged in)
                chat_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='chat-list']")
                if chat_elements:
                    print("SUCCESS: Chat list found - WhatsApp is connected!")
                    whatsapp.is_logged_in = True
                    break
                
                # Check for other elements
                body_text = whatsapp.driver.find_element(By.TAG_NAME, "body").text[:200]
                print(f"Page content preview: {body_text}...")
                
                print(f"Attempt {i+1}/120 - Waiting 5 seconds...")
                time.sleep(5)
                
            except Exception as e:
                print(f"Error checking page: {e}")
                time.sleep(5)
        
        if whatsapp.is_logged_in:
            print("Testing message detection...")
            for j in range(10):
                messages = whatsapp.get_unread_messages()
                print(f"Messages found: {len(messages)}")
                if messages:
                    for msg in messages:
                        print(f"  - {msg['contact']}: {msg['text']}")
                time.sleep(3)
        else:
            print("Could not connect to WhatsApp")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("Press Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()