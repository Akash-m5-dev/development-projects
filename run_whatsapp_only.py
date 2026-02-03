#!/usr/bin/env python3
"""
Simple WhatsApp Web Runner - No Backend Required
Just opens WhatsApp Web and handles basic automation
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleWhatsAppWeb:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.is_logged_in = False
        
    def setup_chrome(self):
        """Setup Chrome browser for WhatsApp Web"""
        print("🌐 Setting up Chrome for WhatsApp Web...")
        
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument("--user-data-dir=./whatsapp_session")
        
        # Keep browser open (not headless)
        # chrome_options.add_argument("--headless")  # Commented out to see the browser
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 30)
            print("✅ Chrome browser started successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to start Chrome: {e}")
            return False
    
    def open_whatsapp_web(self):
        """Open WhatsApp Web"""
        print("📱 Opening WhatsApp Web...")
        
        try:
            self.driver.get("https://web.whatsapp.com")
            print("✅ WhatsApp Web opened")
            return True
        except Exception as e:
            print(f"❌ Failed to open WhatsApp Web: {e}")
            return False
    
    def wait_for_login(self):
        """Wait for user to scan QR code"""
        print("\n📱 WhatsApp Web Login")
        print("=" * 25)
        print("1. Scan the QR code with your WhatsApp mobile app")
        print("2. Wait for WhatsApp Web to load")
        print("3. Keep this window open")
        print()
        
        try:
            # Wait for QR code to appear
            print("⏳ Waiting for QR code...")
            qr_code = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-ref]"))
            )
            print("📱 QR code detected! Please scan with your phone.")
            
            # Wait for QR code to disappear (user scanned)
            print("⏳ Waiting for QR code scan...")
            self.wait.until(
                EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-ref]"))
            )
            
            # Wait for chat list to load
            print("⏳ Loading WhatsApp...")
            self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='chat-list']"))
            )
            
            self.is_logged_in = True
            print("✅ Successfully logged in to WhatsApp Web!")
            return True
            
        except TimeoutException:
            print("❌ Timeout waiting for login. Please try again.")
            return False
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def send_test_message(self):
        """Send a test message to verify functionality"""
        if not self.is_logged_in:
            print("❌ Not logged in to WhatsApp")
            return False
        
        try:
            contact_name = input("\n📝 Enter contact name to send test message (or press Enter to skip): ").strip()
            
            if not contact_name:
                print("⏭️ Skipping test message")
                return True
            
            # Search for contact
            print(f"🔍 Searching for contact: {contact_name}")
            search_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
            )
            search_box.clear()
            search_box.send_keys(contact_name)
            time.sleep(2)
            
            # Click on contact
            contact = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, f"[title*='{contact_name}']"))
            )
            contact.click()
            time.sleep(1)
            
            # Send test message
            message_text = "🏥 Hospital Appointment System Test Message\n\nThis is a test message from the WhatsApp automation system. The system is working correctly!"
            
            message_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']"))
            )
            message_box.clear()
            message_box.send_keys(message_text)
            message_box.send_keys(Keys.ENTER)
            
            print(f"✅ Test message sent to {contact_name}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send test message: {e}")
            return False
    
    def monitor_messages(self):
        """Simple message monitoring"""
        print("\n👀 Monitoring WhatsApp Messages")
        print("=" * 35)
        print("The system is now monitoring WhatsApp Web.")
        print("You can manually interact with WhatsApp in the browser.")
        print("Press Ctrl+C to stop monitoring.")
        print()
        
        try:
            while self.is_logged_in:
                # Just keep the session alive
                # In a real implementation, you would monitor for new messages here
                time.sleep(5)
                
                # Check if still logged in
                try:
                    self.driver.find_element(By.CSS_SELECTOR, "[data-testid='chat-list']")
                except:
                    print("⚠️ WhatsApp session may have expired")
                    break
                    
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped by user")
        except Exception as e:
            print(f"❌ Monitoring error: {e}")
    
    def close(self):
        """Close the browser"""
        if self.driver:
            try:
                print("🔄 Closing browser...")
                self.driver.quit()
                print("✅ Browser closed")
            except Exception as e:
                print(f"⚠️ Error closing browser: {e}")

def main():
    """Main function to run WhatsApp Web"""
    print("📱 WhatsApp Web Automation")
    print("=" * 30)
    print("This will open WhatsApp Web in Chrome browser")
    print("You'll need to scan the QR code with your phone")
    print()
    
    whatsapp = SimpleWhatsAppWeb()
    
    try:
        # Setup Chrome
        if not whatsapp.setup_chrome():
            print("❌ Failed to setup Chrome browser")
            return
        
        # Open WhatsApp Web
        if not whatsapp.open_whatsapp_web():
            print("❌ Failed to open WhatsApp Web")
            return
        
        # Wait for login
        if not whatsapp.wait_for_login():
            print("❌ Failed to login to WhatsApp Web")
            return
        
        # Send test message (optional)
        whatsapp.send_test_message()
        
        # Monitor messages
        whatsapp.monitor_messages()
        
    except KeyboardInterrupt:
        print("\n🛑 WhatsApp automation stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        whatsapp.close()

if __name__ == "__main__":
    main()