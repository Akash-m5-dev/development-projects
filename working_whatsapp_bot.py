#!/usr/bin/env python3
"""
Working WhatsApp Bot - Fixed Selectors
"""

from services.whatsapp_selenium import WhatsAppSelenium
from selenium.webdriver.common.by import By
import time

def main():
    print("WhatsApp Bot - Ready to Work!")
    print("=" * 35)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Opening WhatsApp Web...")
        whatsapp.setup_driver()
        whatsapp.open_whatsapp_web()
        
        # WhatsApp is already connected based on your debug output
        print("Detecting WhatsApp connection...")
        
        # Check if WhatsApp is loaded
        for i in range(10):
            try:
                title = whatsapp.driver.title
                if "WhatsApp" in title:
                    print("SUCCESS: WhatsApp Web is loaded!")
                    whatsapp.is_logged_in = True
                    break
                time.sleep(2)
            except:
                time.sleep(2)
        
        if not whatsapp.is_logged_in:
            print("Could not detect WhatsApp")
            return
        
        print("Now monitoring for new messages...")
        print("Send a message to test the bot!")
        print("Try: 'hello', 'appointment', 'emergency'")
        print()
        
        message_count = 0
        last_check = time.time()
        
        while True:
            try:
                # Look for unread message indicators
                unread_indicators = whatsapp.driver.find_elements(
                    By.CSS_SELECTOR, 
                    "[data-testid='cell-frame-container']"
                )
                
                new_messages_found = False
                
                for chat_container in unread_indicators[:5]:  # Check first 5 chats
                    try:
                        # Look for unread count or new message indicators
                        unread_badge = chat_container.find_elements(By.CSS_SELECTOR, "[data-testid='icon-unread-count']")
                        
                        if unread_badge:
                            print(f"\\nFound unread messages! Clicking chat...")
                            chat_container.click()
                            time.sleep(2)
                            
                            # Get contact name
                            try:
                                contact_elem = whatsapp.driver.find_element(By.CSS_SELECTOR, "header span[title]")
                                contact_name = contact_elem.get_attribute("title")
                            except:
                                contact_name = "Unknown Contact"
                            
                            # Get recent messages
                            try:
                                message_elements = whatsapp.driver.find_elements(
                                    By.CSS_SELECTOR,
                                    "[data-testid='conversation-panel-messages'] [data-testid='msg-container']"
                                )
                                
                                # Get the last few messages
                                for msg_elem in message_elements[-3:]:
                                    try:
                                        text_elem = msg_elem.find_element(By.CSS_SELECTOR, "span.selectable-text")
                                        message_text = text_elem.text.strip()
                                        
                                        if message_text:
                                            message_count += 1
                                            print(f"=== MESSAGE {message_count} ===")
                                            print(f"From: {contact_name}")
                                            print(f"Text: {message_text}")
                                            
                                            # Generate response
                                            response = whatsapp.process_message(message_text)
                                            print(f"Bot Response: {response}")
                                            
                                            # Send reply
                                            try:
                                                message_box = whatsapp.driver.find_element(
                                                    By.CSS_SELECTOR, 
                                                    "[data-testid='conversation-compose-box-input']"
                                                )
                                                message_box.click()
                                                message_box.clear()
                                                message_box.send_keys(response)
                                                
                                                send_button = whatsapp.driver.find_element(
                                                    By.CSS_SELECTOR,
                                                    "[data-testid='send']"
                                                )
                                                send_button.click()
                                                
                                                print("✓ Reply sent successfully!")
                                                new_messages_found = True
                                                
                                            except Exception as e:
                                                print(f"✗ Failed to send reply: {e}")
                                            
                                            print("-" * 40)
                                    except:
                                        continue
                            except Exception as e:
                                print(f"Error reading messages: {e}")
                    except:
                        continue
                
                if not new_messages_found:
                    # Show activity indicator
                    current_time = time.time()
                    if current_time - last_check > 10:  # Every 10 seconds
                        print(".", end="", flush=True)
                        last_check = current_time
                
                time.sleep(3)  # Check every 3 seconds
                
            except KeyboardInterrupt:
                print("\\nBot stopped by user")
                break
            except Exception as e:
                print(f"\\nError in monitoring: {e}")
                time.sleep(5)
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("\\nPress Enter to close Chrome...")
        input()
        whatsapp.close()

if __name__ == "__main__":
    main()