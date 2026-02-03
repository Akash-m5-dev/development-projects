#!/usr/bin/env python3

from services.whatsapp_selenium import WhatsAppSelenium
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    print("Starting WhatsApp Selenium Bot...")
    print("Make sure you have Chrome browser installed")
    print("The bot will open WhatsApp Web and wait for QR code scan")
    print("Press Ctrl+C to stop the bot")
    
    whatsapp_bot = WhatsAppSelenium(headless=False)
    
    try:
        whatsapp_bot.setup_driver()
        whatsapp_bot.open_whatsapp_web()
        whatsapp_bot.wait_for_qr_scan()
        whatsapp_bot.start_monitoring()
        
    except KeyboardInterrupt:
        print("\nBot stopped by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        whatsapp_bot.close()

if __name__ == "__main__":
    main()