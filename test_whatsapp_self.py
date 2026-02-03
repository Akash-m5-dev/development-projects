#!/usr/bin/env python3
"""
WhatsApp Self-Test - Send message to yourself
"""

from services.whatsapp_selenium import WhatsAppSelenium
import time

def main():
    print("WhatsApp Self-Test")
    print("=" * 20)
    print("1. Scan QR code")
    print("2. Bot will send a test message to 'Me (You)'")
    print("3. Then monitor for responses")
    print()
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Setting up Chrome...")
        whatsapp.setup_driver()
        
        print("Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("Scan QR code now...")
        whatsapp.wait_for_qr_scan(timeout=300)
        
        print("SUCCESS: WhatsApp connected!")
        
        # Send test message to yourself
        print("Sending test message to yourself...")
        test_message = "🤖 Hospital Bot Test: Please reply with 'hello' to test auto-response"
        
        if whatsapp.send_message("Me", test_message):
            print("✅ Test message sent to yourself!")
        else:
            print("❌ Failed to send test message")
        
        print("Now reply to the message from your phone...")
        print("Monitoring for responses (2 minutes)...")
        
        # Monitor for messages
        for i in range(24):  # 2 minutes
            try:
                messages = whatsapp.get_unread_messages()
                if messages:
                    print(f"📨 New messages: {len(messages)}")
                    for msg in messages:
                        print(f"  👤 {msg['contact']}: {msg['text']}")
                        # Send auto-reply
                        response = whatsapp.process_message(msg['text'])
                        print(f"  🤖 Bot reply: {response}")
                        whatsapp.send_reply_to_current_chat(response)
                else:
                    print("📭 No new messages")
                
                time.sleep(5)
            except Exception as e:
                print(f"❌ Error: {e}")
                break
        
        print("✅ Test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
    finally:
        whatsapp.close()
        print("Chrome closed")

if __name__ == "__main__":
    main()