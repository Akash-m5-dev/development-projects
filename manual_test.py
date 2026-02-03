#!/usr/bin/env python3
"""
Manual WhatsApp Test - Send Message to Yourself
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def main():
    print("Manual WhatsApp Message Test")
    print("=" * 35)
    print("This will send a test message to yourself")
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for WhatsApp to load...")
        time.sleep(5)
        
        print("Looking for chats...")
        
        # Find any chat to click on
        chat_containers = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='cell-frame-container']")
        
        if chat_containers:
            print(f"Found {len(chat_containers)} chats")
            
            # Click on first chat
            print("Clicking on first chat...")
            chat_containers[0].click()
            time.sleep(2)
            
            # Send a test message
            print("Sending test message...")
            try:
                message_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                message_box.click()
                message_box.send_keys("🤖 Hospital Bot Test - Please reply with 'hello'")
                message_box.send_keys(Keys.ENTER)
                print("✓ Test message sent!")
                
                # Wait and check for new messages
                print("Waiting for response (30 seconds)...")
                for i in range(10):
                    time.sleep(3)
                    
                    # Look for new messages
                    try:
                        message_elements = whatsapp.driver.find_elements(
                            By.CSS_SELECTOR,
                            "[data-testid='msg-container'] span.selectable-text"
                        )
                        
                        if message_elements:
                            latest_message = message_elements[-1].text.strip()
                            print(f"Latest message: {latest_message}")
                            
                            # If it's a response to our test, reply
                            if "hello" in latest_message.lower() and "🤖" not in latest_message:
                                print("Found response! Sending bot reply...")
                                
                                response = whatsapp.process_message(latest_message)
                                print(f"Bot response: {response}")
                                
                                message_box.click()
                                message_box.clear()
                                message_box.send_keys(response)
                                message_box.send_keys(Keys.ENTER)
                                
                                print("✓ Bot reply sent successfully!")
                                break
                        
                    except Exception as e:
                        print(f"Error checking messages: {e}")
                
            except Exception as e:
                print(f"Error sending message: {e}")
        else:
            print("No chats found")
        
        print("\\nTest completed. Check your WhatsApp!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("Press Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()