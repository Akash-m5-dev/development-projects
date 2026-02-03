#!/usr/bin/env python3
"""
Manual WhatsApp Test - Keep Chrome Open
"""

from services.whatsapp_selenium import WhatsAppSelenium
import time

def main():
    print("Manual WhatsApp Test")
    print("=" * 25)
    print("1. Chrome will open")
    print("2. SCAN QR CODE with your phone")
    print("3. Send messages manually in Chrome")
    print("4. Press Ctrl+C to stop")
    print()
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("Setting up Chrome...")
        whatsapp.setup_driver()
        
        print("Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("SCAN THE QR CODE NOW!")
        print("After scanning, you can:")
        print("- Click any chat in Chrome")
        print("- Type messages manually")
        print("- Bot will monitor and respond")
        print()
        
        # Try to wait for QR scan, but continue even if it fails
        try:
            whatsapp.wait_for_qr_scan(timeout=60)  # 1 minute
            print("SUCCESS: WhatsApp connected!")
        except:
            print("QR scan timeout - but Chrome stays open")
            print("You can still scan manually and test")
        
        print("Chrome is open - test manually now...")
        print("Press Ctrl+C when done testing")
        
        # Keep running and monitoring
        while True:
            try:
                time.sleep(5)
                print("Monitoring... (Chrome stays open)")
            except KeyboardInterrupt:
                print("Stopping...")
                break
        
    except KeyboardInterrupt:
        print("Test stopped by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        input("Press Enter to close Chrome...")
        whatsapp.close()
        print("Chrome closed")

if __name__ == "__main__":
    main()