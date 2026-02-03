#!/usr/bin/env python3
"""
Simple WhatsApp Debug Script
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
    print("🔧 Simple WhatsApp Debug Test")
    print("=" * 40)
    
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
        input("📱 Please scan QR code and press Enter when ready...")
        
        print("🔍 Starting simple monitoring...")
        
        for i in range(20):  # Run for 20 cycles
            try:
                print(f"\n--- Check #{i+1} ---")
                
                # Check for input box
                input_boxes = driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                print(f"Input boxes found: {len(input_boxes)}")
                
                if input_boxes:
                    # Check for messages
                    messages = driver.find_elements(By.CSS_SELECTOR, "[data-testid='msg-container']")
                    print(f"Message containers found: {len(messages)}")
                    
                    if messages:
                        # Get last message
                        last_msg = messages[-1]
                        text_elements = last_msg.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                        
                        if text_elements:
                            text = text_elements[0].text.strip()
                            print(f"Last message: '{text}'")
                            
                            # Check if incoming
                            is_incoming = "message-in" in last_msg.get_attribute("class")
                            print(f"Is incoming: {is_incoming}")
                        else:
                            print("No text in last message")
                    else:
                        print("No messages found")
                else:
                    print("❌ Not in a conversation - please open a chat")
                
                time.sleep(3)
                
            except Exception as e:
                print(f"Error in check #{i+1}: {e}")
                time.sleep(3)
        
        print("\n✅ Debug test completed")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()