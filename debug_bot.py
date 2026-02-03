#!/usr/bin/env python3
"""
Debug WhatsApp Bot - Shows what happens when you click a chat
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def main():
    print("Debug WhatsApp Bot")
    print("=" * 20)
    print("This will show debug info when you click on a chat")
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for WhatsApp to load...")
        time.sleep(10)
        
        print("Click on any chat in Chrome now...")
        print("Debug info will appear below:")
        print()
        
        while True:
            try:
                # Check if we can find the message input box
                input_boxes = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                print(f"Message input boxes found: {len(input_boxes)}")
                
                if input_boxes:
                    print("✓ You're in a conversation!")
                    
                    # Look for messages
                    message_selectors = [
                        "span.selectable-text",
                        "[data-testid='conversation-msg-text']",
                        "div[data-testid='msg-container'] span",
                        ".message-text"
                    ]
                    
                    for selector in message_selectors:
                        messages = whatsapp.driver.find_elements(By.CSS_SELECTOR, selector)
                        print(f"Messages with '{selector}': {len(messages)}")
                        
                        if messages:
                            print("Recent messages:")
                            for i, msg in enumerate(messages[-3:]):
                                try:
                                    text = msg.text.strip()
                                    print(f"  {i+1}: {text[:50]}...")
                                except:
                                    print(f"  {i+1}: Could not read text")
                    
                    # Try to send a test message
                    print("\\nTrying to send test message...")
                    try:
                        input_box = input_boxes[0]
                        input_box.click()
                        time.sleep(1)
                        input_box.send_keys("🤖 Bot test - type 'hello' to test response")
                        input_box.send_keys(Keys.ENTER)
                        print("✓ Test message sent!")
                        
                        # Wait and check for response
                        print("Waiting for your response (type 'hello')...")
                        for i in range(10):
                            time.sleep(2)
                            messages = whatsapp.driver.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                            if messages:
                                last_msg = messages[-1].text.strip()
                                print(f"Last message: {last_msg}")
                                
                                if "hello" in last_msg.lower() and "🤖" not in last_msg:
                                    print("Found your 'hello'! Sending bot response...")
                                    
                                    response = "Hello! Welcome to our hospital. How can I assist you today?"
                                    input_box.click()
                                    input_box.clear()
                                    input_box.send_keys(f"🤖 {response}")
                                    input_box.send_keys(Keys.ENTER)
                                    
                                    print("✓ Bot response sent!")
                                    break
                        
                        break  # Exit after test
                        
                    except Exception as e:
                        print(f"✗ Error sending message: {e}")
                
                else:
                    print("✗ Not in a conversation - click on a chat first")
                
                time.sleep(3)
                
            except KeyboardInterrupt:
                print("\\nStopped by user")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(3)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("\\nPress Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()