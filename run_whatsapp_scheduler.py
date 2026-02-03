#!/usr/bin/env python3
"""
Simple WhatsApp Test with Extended Timeout
"""

from services.whatsapp_selenium import WhatsAppSelenium
import time

def main():
    print("WhatsApp Integration Test")
    print("=" * 30)
    print("Chrome will open - scan QR code within 5 minutes")
    print("Press Ctrl+C to stop")
    print()
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Setting up Chrome...")
        whatsapp.setup_driver()
        
        print("Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("Waiting for QR scan (5 minutes timeout)...")
        whatsapp.wait_for_qr_scan(timeout=300)
        
        print("SUCCESS: WhatsApp connected!")
        print("Monitoring messages for 2 minutes...")
        
        # Monitor for messages
        for i in range(24):  # 2 minutes
            try:
                messages = whatsapp.get_unread_messages()
                if messages:
                    print(f"New messages: {len(messages)}")
                    for msg in messages:
                        print(f"  {msg['contact']}: {msg['text']}")
                        # Send auto-reply
                        response = whatsapp.process_message(msg['text'])
                        whatsapp.send_reply_to_current_chat(response)
                else:
                    print("No new messages")
                
                time.sleep(5)
            except Exception as e:
                print(f"Error: {e}")
                break
        
        print("Test completed successfully!")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        whatsapp.close()
        print("Chrome closed")

if __name__ == "__main__":
    main()