#!/usr/bin/env python3
"""
Simple WhatsApp Integration Test
"""

from services.whatsapp_selenium import WhatsAppSelenium
import time

def test_whatsapp():
    print("Testing WhatsApp Integration...")
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Setting up Chrome driver...")
        whatsapp.setup_driver()
        
        print("Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("Please scan the QR code with your WhatsApp mobile app")
        print("You have 2 minutes to scan...")
        
        # Wait for QR scan with longer timeout
        whatsapp.wait_for_qr_scan(timeout=120)
        
        print("WhatsApp Web connected successfully!")
        print("Monitoring for 30 seconds...")
        
        # Monitor for a short time
        for i in range(6):
            messages = whatsapp.get_unread_messages()
            if messages:
                print(f"Found {len(messages)} new messages")
                for msg in messages:
                    print(f"  From: {msg['contact']}")
                    print(f"  Text: {msg['text']}")
            else:
                print("No new messages")
            
            time.sleep(5)
        
        print("WhatsApp integration test completed!")
        
    except Exception as e:
        print(f"Test failed: {e}")
    finally:
        whatsapp.close()

if __name__ == "__main__":
    test_whatsapp()