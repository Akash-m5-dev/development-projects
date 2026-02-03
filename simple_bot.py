#!/usr/bin/env python3
"""
Simple WhatsApp Bot - Manual Chat Selection
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def main():
    print("Simple WhatsApp Bot")
    print("=" * 20)
    print("1. Chrome will open with WhatsApp Web")
    print("2. MANUALLY CLICK on any chat")
    print("3. Bot will start monitoring that chat")
    print("4. Send messages to test bot responses")
    print()
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for WhatsApp to load...")
        time.sleep(10)
        
        print("Please CLICK on any chat in the Chrome window...")
        print("Waiting for you to select a chat...")
        
        # Wait for user to manually click on a chat
        chat_selected = False
        for i in range(60):  # Wait up to 5 minutes
            try:
                input_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                if input_box:
                    print(f"\\n✓ Chat selected! Bot is now active.")
                    chat_selected = True
                    break
            except:
                pass
            
            if i % 10 == 0:  # Every 50 seconds
                print(f"Still waiting... ({i//10 + 1}/6) - Click on a chat in Chrome")
            time.sleep(5)
        
        if not chat_selected:
            print("No chat selected. Exiting...")
            return
        
        # Send welcome message
        try:
            input_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
            input_box.click()
            input_box.send_keys("🤖 Hospital Bot is now active! Send 'hello' to test.")
            input_box.send_keys(Keys.ENTER)
            print("✓ Welcome message sent!")
        except Exception as e:
            print(f"Could not send welcome message: {e}")
        
        print("\\nBot is monitoring messages...")
        print("Send these to test:")
        print("- 'hello' → Greeting")
        print("- 'appointment' → Booking info")
        print("- 'emergency' → Emergency help")
        print()
        
        # Monitor messages
        last_message = ""
        message_count = 0
        
        while True:
            try:
                # Get all message elements
                messages = whatsapp.driver.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                
                if messages:
                    current_message = messages[-1].text.strip()
                    
                    # Check if it's a new message (not from bot)
                    if (current_message != last_message and 
                        current_message and 
                        "🤖" not in current_message and
                        len(current_message) > 0):
                        
                        last_message = current_message
                        message_count += 1
                        
                        print(f"\\n=== MESSAGE {message_count} ===")
                        print(f"Received: {current_message}")
                        
                        # Generate bot response
                        response = whatsapp.process_message(current_message)
                        print(f"Bot Reply: {response}")
                        
                        # Send response
                        try:
                            input_box = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                            input_box.click()
                            input_box.clear()
                            input_box.send_keys(f"🤖 {response}")
                            input_box.send_keys(Keys.ENTER)
                            
                            print("✓ Response sent!")
                            print("-" * 30)
                            
                        except Exception as e:
                            print(f"✗ Failed to send response: {e}")
                
                time.sleep(2)  # Check every 2 seconds
                
            except KeyboardInterrupt:
                print("\\nBot stopped by user")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(3)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("\\nPress Enter to close Chrome...")
        whatsapp.close()

if __name__ == "__main__":
    main()