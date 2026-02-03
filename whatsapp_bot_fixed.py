#!/usr/bin/env python3
"""
Fixed WhatsApp Bot with correct selectors
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
import time
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppBot:
    def __init__(self):
        self.driver = None
        self.is_logged_in = False
        self.last_message = ""
        self.processed_messages = set()  # Track processed messages
        
    def setup_driver(self):
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        session_dir = Path("./whatsapp_session")
        session_dir.mkdir(exist_ok=True)
        chrome_options.add_argument(f"--user-data-dir={session_dir.absolute()}")
        
        try:
            chromedriver_path = Path("./drivers/chromedriver.exe")
            if chromedriver_path.exists():
                service = Service(executable_path=str(chromedriver_path.absolute()))
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                self.driver = webdriver.Chrome(options=chrome_options)
            
            logger.info("✅ Chrome driver initialized")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Chrome: {e}")
            raise
    
    def open_whatsapp(self):
        self.driver.get("https://web.whatsapp.com")
        logger.info("🌐 WhatsApp Web opened")
        
        # Wait for login
        input("📱 Please scan QR code, OPEN A CHAT, and press Enter when ready...")
        self.is_logged_in = True
        logger.info("✅ WhatsApp connected!")
    
    def find_input_box(self):
        """Find the message input box using working selectors"""
        selectors = [
            "div[contenteditable='true'][data-tab='10']",  # Primary selector
            "div[contenteditable='true'][role='textbox']", # Alternative
            "div[data-lexical-editor='true']"              # Fallback
        ]
        
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for elem in elements:
                    aria_label = elem.get_attribute("aria-label") or ""
                    # Look for message input (not search)
                    if "Type" in aria_label or "message" in aria_label.lower():
                        return elem
            except:
                continue
        return None
    
    def get_messages(self):
        """Get all message elements"""
        selectors = [
            "div[class*='message']",
            "div[class*='focusable-list-item']"
        ]
        
        for selector in selectors:
            try:
                messages = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if messages:
                    return messages
            except:
                continue
        return []
    
    def get_message_text(self, message_element):
        """Extract text from message element"""
        try:
            # Try multiple selectors for message text
            text_selectors = [
                "span.selectable-text",
                "div[class*='selectable-text']",
                ".copyable-text span",
                "span"
            ]
            
            for selector in text_selectors:
                text_elements = message_element.find_elements(By.CSS_SELECTOR, selector)
                if text_elements:
                    text = text_elements[0].text.strip()
                    if text:
                        return text
            
            # Fallback: get direct text
            return message_element.text.strip()
        except:
            return ""
    
    def is_incoming_message(self, message_element):
        """Check if message is incoming (not sent by us)"""
        try:
            classes = message_element.get_attribute("class") or ""
            
            # Debug: log the classes to understand the structure
            logger.info(f"🔍 Message classes: {classes}")
            
            # SPECIAL CASE: If messaging yourself, treat all messages as "incoming" for bot testing
            # This allows the bot to respond to your own messages for testing purposes
            
            # Check if this might be a self-chat (all messages are message-out)
            # In this case, we'll treat messages as incoming if they don't contain bot indicator
            if "message-out" in classes:
                # For testing purposes, treat your own messages as incoming
                # unless they contain the bot emoji
                return True
            
            # Normal logic for conversations with others
            if any(indicator in classes for indicator in ["message-in", "incoming"]):
                return True
            
            return False  # Default to outgoing
        except Exception as e:
            logger.error(f"Error checking message direction: {e}")
            return True  # Default to incoming
    
    def process_message(self, text):
        """Generate response based on message"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ["hello", "hi", "hey"]):
            return "Hello! Welcome to our hospital. How can I help you today?"
        elif any(word in text_lower for word in ["appointment", "book"]):
            return "I can help you book an appointment! Please provide your name and preferred date."
        elif any(word in text_lower for word in ["hours", "time"]):
            return "Hospital Hours: Emergency 24/7, General Mon-Fri 8AM-6PM"
        elif any(word in text_lower for word in ["test", "bot"]):
            return "Bot is working! I'm here to help with hospital services."
        else:
            return f"Thank you for your message. How can I assist you today?"
    
    def send_message(self, text):
        """Send a message"""
        try:
            input_box = self.find_input_box()
            if not input_box:
                logger.error("❌ Could not find input box")
                return False
            
            input_box.click()
            time.sleep(0.5)
            input_box.clear()
            
            # Remove emojis and special characters that ChromeDriver can't handle
            clean_text = text.encode('ascii', 'ignore').decode('ascii')
            if not clean_text.strip():
                clean_text = "Bot response: " + text.replace("🤖", "").replace("👋", "").replace("📅", "").replace("🕐", "").replace("🚨", "").replace("📍", "").replace("👨‍⚕️", "").replace("💳", "")
            
            # Add simple bot prefix
            message_to_send = f"[BOT] {clean_text}"
            
            input_box.send_keys(message_to_send)
            input_box.send_keys(Keys.ENTER)
            
            logger.info(f"✅ Sent: {message_to_send}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send message: {e}")
            return False
    
    def monitor_messages(self):
        """Main monitoring loop"""
        logger.info("🔍 Starting message monitoring...")
        
        while self.is_logged_in:
            try:
                # Check if we have input box (in conversation)
                input_box = self.find_input_box()
                
                if input_box:
                    logger.info("✅ In conversation - monitoring messages")
                    
                    # Get all messages
                    messages = self.get_messages()
                    logger.info(f"📊 Found {len(messages)} messages")
                    
                    if messages:
                        # Check the last few messages for new ones
                        for msg in messages[-3:]:  # Check last 3 messages
                            text = self.get_message_text(msg)
                            is_incoming = self.is_incoming_message(msg)
                            
                            logger.info(f"📱 Message: '{text}' | Incoming: {is_incoming}")
                            
                            # Process new incoming messages
                            message_id = f"{text}_{int(time.time() / 10)}"  # Group by 10-second windows
                            
                            if (is_incoming and 
                                text != self.last_message and 
                                message_id not in self.processed_messages and
                                text and 
                                len(text) > 0 and
                                "[BOT]" not in text and  # Don't respond to bot messages
                                "🤖" not in text):
                                
                                self.last_message = text
                                self.processed_messages.add(message_id)
                                logger.info(f"🔥 NEW INCOMING MESSAGE: {text}")
                                
                                # Generate and send response
                                response = self.process_message(text)
                                if self.send_message(response):
                                    # Wait longer after sending to avoid loops
                                    time.sleep(5)
                                
                                break  # Process one message at a time
                else:
                    logger.info("❌ Not in conversation - please open a chat")
                
                time.sleep(5)  # Increased from 3 to 5 seconds
                
            except Exception as e:
                logger.error(f"❌ Error in monitoring: {e}")
                time.sleep(5)
    
    def close(self):
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ Browser closed")
            except:
                pass

def main():
    print("🤖 WhatsApp Hospital Bot - FIXED VERSION")
    print("=" * 50)
    
    bot = WhatsAppBot()
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        bot.monitor_messages()
        
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()