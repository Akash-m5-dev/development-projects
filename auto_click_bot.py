#!/usr/bin/env python3
"""
Auto-Click WhatsApp Bot - Automatically opens a chat
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def main():
    print("Auto-Click WhatsApp Bot")
    print("=" * 25)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for WhatsApp to load...")
        time.sleep(10)
        
        print("Looking for chats to click on...")
        
        # Try to find and click on a chat
        chat_clicked = False
        for attempt in range(5):
            try:
                # Look for chat elements with different selectors
                chat_selectors = [
                    "div[role='button']",
                    "div[tabindex='0']",
                    "[data-testid='cell-frame-container']"
                ]
                
                for selector in chat_selectors:
                    chat_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, selector)
                    print(f"Found {len(chat_elements)} elements with selector: {selector}")
                    
                    if chat_elements:
                        # Try to click on the first few elements
                        for i, chat in enumerate(chat_elements[:5]):
                            try:
                                print(f"Trying to click element {i+1}...")
                                chat.click()
                                time.sleep(3)
                                
                                # Check if we're now in a conversation
                                input_boxes = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                                if input_boxes:
                                    print(f"✓ Successfully opened a chat!")
                                    chat_clicked = True
                                    break
                                    
                            except Exception as e:
                                print(f"Could not click element {i+1}: {e}")
                        
                        if chat_clicked:
                            break
                
                if chat_clicked:
                    break
                    
                print(f"Attempt {attempt+1}/5 - Retrying...")
                time.sleep(2)
                
            except Exception as e:
                print(f"Error in attempt {attempt+1}: {e}")
        
        if not chat_clicked:
            print("Could not automatically open a chat.")
            print("Please manually click on any chat in Chrome window.")
            
            # Wait for manual click
            for i in range(30):
                input_boxes = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                if input_boxes:
                    print("✓ Chat opened manually!")
                    chat_clicked = True
                    break
                print(f"Waiting for manual chat click... ({i+1}/30)")
                time.sleep(2)
        
        if chat_clicked:
            print("\\n🤖 Bot is now active in the chat!")
            print("Send a message to test the bot response")
            print("Try: 'hello', 'appointment', 'emergency'")
            print()
            
            # Send initial test message
            try:
                input_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                input_box.click()
                input_box.send_keys("🤖 Hospital Bot is now active! Type 'hello' to test.")
                input_box.send_keys(Keys.ENTER)
                print("✓ Initial bot message sent!")
            except Exception as e:
                print(f"Could not send initial message: {e}")
            
            # Monitor for responses
            last_message = ""
            message_count = 0
            
            while True:
                try:
                    # Look for messages
                    message_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                    
                    if message_elements:
                        current_message = message_elements[-1].text.strip()
                        
                        # Check if it's a new message
                        if current_message != last_message and current_message and "🤖" not in current_message:
                            last_message = current_message
                            message_count += 1
                            
                            print(f"\\n=== NEW MESSAGE {message_count} ===")
                            print(f"Text: {current_message}")
                            
                            # Generate response
                            response = whatsapp.process_message(current_message)
                            print(f"Bot Response: {response}")
                            
                            # Send reply
                            try:
                                input_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                                input_box.click()
                                input_box.clear()
                                input_box.send_keys(f"🤖 {response}")
                                input_box.send_keys(Keys.ENTER)
                                
                                print("✓ Reply sent successfully!")
                                print("-" * 40)
                                
                            except Exception as e:
                                print(f"✗ Failed to send reply: {e}")
                    
                    time.sleep(2)
                    
                except KeyboardInterrupt:
                    print("\\nBot stopped by user")
                    break
                except Exception as e:
                    print(f"Error in monitoring: {e}")
                    time.sleep(3)
        else:
            print("Could not open any chat. Bot cannot function.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("\\nPress Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()