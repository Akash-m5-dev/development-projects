#!/usr/bin/env python3
"""
Active WhatsApp Message Monitor
"""

from services.whatsapp_selenium import WhatsAppSelenium
import time

def main():
    print("WhatsApp Message Monitor")
    print("=" * 30)
    print("1. Chrome will open")
    print("2. Scan QR code with your phone")
    print("3. Send messages to test bot responses")
    print("4. Press Ctrl+C to stop")
    print()
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Setting up Chrome...")
        whatsapp.setup_driver()
        
        print("Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("Please scan QR code now...")
        
        # Wait for login (either QR scan or already logged in)
        logged_in = False
        for attempt in range(60):  # 5 minutes total
            try:
                # Check if already logged in or QR was scanned
                from selenium.webdriver.common.by import By
                chat_list = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='chat-list']")
                if chat_list:
                    whatsapp.is_logged_in = True
                    logged_in = True
                    print("SUCCESS: WhatsApp is connected!")
                    break
                    
                print(f"Waiting for QR scan... ({attempt+1}/60)")
                time.sleep(5)
            except Exception as e:
                print(f"Check error: {e}")
                time.sleep(5)
        
        if not logged_in:
            print("Could not connect to WhatsApp")
            print("But Chrome stays open for manual testing...")
        
        print()
        print("Now monitoring for messages...")
        print("Send a message to your WhatsApp to test!")
        print("Try: 'hello', 'appointment', 'emergency'")
        print()
        
        # Active monitoring loop
        message_count = 0
        while True:
            try:
                if whatsapp.is_logged_in:
                    messages = whatsapp.get_unread_messages()
                    if messages:
                        message_count += len(messages)
                        print(f"\n=== NEW MESSAGES ({message_count} total) ===")
                        for msg in messages:
                            print(f"From: {msg['contact']}")
                            print(f"Text: {msg['text']}")
                            
                            # Generate and send response
                            response = whatsapp.process_message(msg['text'])
                            print(f"Bot Response: {response}")
                            
                            # Try to send reply
                            if whatsapp.send_reply_to_current_chat(response):
                                print("Reply sent successfully")
                            else:
                                print("Failed to send reply")
                            print("-" * 40)
                    else:
                        print(".", end="", flush=True)  # Show activity
                else:
                    # Try to detect login again
                    from selenium.webdriver.common.by import By
                    try:
                        chat_list = whatsapp.driver.find_elements(By.CSS_SELECTOR, "[data-testid='chat-list']")
                        if chat_list:
                            whatsapp.is_logged_in = True
                            print("\nWhatsApp connected! Now monitoring...")
                        else:
                            print("Waiting for login...", end="", flush=True)
                    except:
                        print("Connection check failed")
                
                time.sleep(3)  # Check every 3 seconds
                
            except KeyboardInterrupt:
                print("\\nStopping monitor...")
                break
            except Exception as e:
                print(f"\\nError: {e}")
                time.sleep(5)
        
    except KeyboardInterrupt:
        print("\\nMonitor stopped by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("\\nPress Enter to close Chrome...")
        input()
        whatsapp.close()
        print("Chrome closed")

if __name__ == "__main__":
    main()