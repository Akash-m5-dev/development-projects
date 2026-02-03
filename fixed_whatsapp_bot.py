#!/usr/bin/env python3
"""
Fixed WhatsApp Bot - Using Correct Selectors
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time

def main():
    print("Fixed WhatsApp Bot")
    print("=" * 20)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        print("Waiting for WhatsApp to load...")
        time.sleep(10)
        
        print("Bot is ready! Monitoring for messages...")
        print("Click on any chat in Chrome and type a message to test")
        print()
        
        message_count = 0
        
        while True:
            try:
                # Find chat contacts using span[title] selector
                contact_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "span[title]")
                
                # Look for clickable chat containers
                chat_buttons = whatsapp.driver.find_elements(By.CSS_SELECTOR, "div[role='button']")
                
                # Check if we're in a conversation
                try:
                    conversation_input = whatsapp.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                    
                    # We're in a chat - check for new messages
                    message_elements = whatsapp.driver.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                    
                    if message_elements:
                        # Get the last message
                        last_message = message_elements[-1].text.strip()
                        
                        # Check if it's a new message (not from bot)
                        if last_message and "🤖" not in last_message and len(last_message) > 0:
                            
                            # Simple check to avoid responding to old messages
                            current_time = time.time()
                            if not hasattr(main, 'last_message_text') or main.last_message_text != last_message:
                                main.last_message_text = last_message
                                
                                message_count += 1
                                print(f"\\n=== NEW MESSAGE {message_count} ===")
                                print(f"Text: {last_message}")
                                
                                # Generate bot response
                                response = whatsapp.process_message(last_message)
                                print(f"Bot Response: {response}")
                                
                                # Send reply
                                try:
                                    conversation_input.click()
                                    time.sleep(1)
                                    conversation_input.clear()
                                    conversation_input.send_keys(f"🤖 {response}")
                                    conversation_input.send_keys(Keys.ENTER)
                                    
                                    print("✓ Reply sent successfully!")
                                    print("-" * 40)
                                    
                                except Exception as e:
                                    print(f"✗ Failed to send reply: {e}")
                
                except:
                    # Not in a conversation - show available chats
                    if contact_elements:
                        print(f"Found {len(contact_elements)} contacts. Click on a chat to start monitoring.")
                        for i, elem in enumerate(contact_elements[:5]):
                            try:
                                title = elem.get_attribute("title")
                                if title and len(title) > 0:
                                    print(f"  - {title}")
                            except:
                                pass
                    else:
                        print("No chats found. Make sure WhatsApp Web is loaded.")
                
                print(".", end="", flush=True)
                time.sleep(3)
                
            except KeyboardInterrupt:
                print("\\nBot stopped by user")
                break
            except Exception as e:
                print(f"\\nError: {e}")
                time.sleep(5)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("\\nPress Enter to close...")
        whatsapp.close()

if __name__ == "__main__":
    main()