from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import logging
from typing import List, Dict, Optional
import re
import os
import shutil
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppSelenium:
    def __init__(self, headless: bool = False):
        self.driver = None
        self.wait = None
        self.headless = headless
        self.is_logged_in = False
        self.processed_messages = set()
        self.last_message = ""
        
    def setup_driver(self):
        chrome_options = Options()
        
        # Basic Chrome options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins")
        
        # Create session directory
        session_dir = Path("./whatsapp_session")
        session_dir.mkdir(exist_ok=True)
        chrome_options.add_argument(f"--user-data-dir={session_dir.absolute()}")
        
        if self.headless:
            chrome_options.add_argument("--headless")
            
        try:
            # Use ChromeDriver from drivers folder
            chromedriver_path = Path("./drivers/chromedriver.exe")
            
            if chromedriver_path.exists():
                service = Service(executable_path=str(chromedriver_path.absolute()))
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                logger.info(f"Using ChromeDriver from: {chromedriver_path}")
            else:
                # Use webdriver-manager as fallback
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
                logger.info("Using ChromeDriver from webdriver-manager")
                
            self.wait = WebDriverWait(self.driver, 30)
            logger.info("Chrome driver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Chrome driver: {e}")
            raise
    
    def open_whatsapp_web(self):
        try:
            self.driver.get("https://web.whatsapp.com")
            logger.info("WhatsApp Web opened")
        except Exception as e:
            logger.error(f"Failed to open WhatsApp Web: {e}")
            raise
    
    def wait_for_qr_scan(self, timeout: int = 300):  # Increased to 5 minutes
        try:
            logger.info("Waiting for QR code scan...")
            
            # Check if already logged in
            try:
                chat_elements = self.driver.find_elements(By.CSS_SELECTOR, "span[title]")
                if len(chat_elements) > 5:  # If we see many contacts, we're logged in
                    self.is_logged_in = True
                    logger.info("Already logged in to WhatsApp Web")
                    return
            except:
                pass
            
            # Wait for QR code to appear or login to complete
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    # Check for QR code
                    qr_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-ref]")
                    if qr_elements:
                        logger.info("QR code detected. Please scan with your phone.")
                    
                    # Check if logged in (look for contacts)
                    contact_elements = self.driver.find_elements(By.CSS_SELECTOR, "span[title]")
                    if len(contact_elements) > 5:
                        self.is_logged_in = True
                        logger.info("Successfully logged in to WhatsApp Web")
                        return
                    
                    time.sleep(2)
                except Exception as e:
                    logger.error(f"Error checking login status: {e}")
                    time.sleep(2)
            
            # Timeout reached
            raise TimeoutException("Timeout waiting for QR code scan")
            
        except TimeoutException:
            logger.error("Timeout waiting for QR code scan")
            raise
        except Exception as e:
            logger.error(f"Error during QR scan process: {e}")
            raise
    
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
            
            # For testing with self-chat, treat all messages as incoming
            # unless they contain bot indicators
            if "message-out" in classes:
                return True  # Allow self-chat testing
            
            # Normal logic for conversations with others
            if any(indicator in classes for indicator in ["message-in", "incoming"]):
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error checking message direction: {e}")
            return True
        messages = []
        try:
            # Check if we're in a conversation
            try:
                input_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                
                # We're in a chat - get recent messages
                message_elements = self.driver.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                
                if message_elements:
                    # Get the last message
                    last_message = message_elements[-1].text.strip()
                    
                    # Check if it's a new message (not from bot)
                    if last_message and "" not in last_message:
                        msg_id = f"current_chat_{int(time.time())}_{hash(last_message)}"
                        
                        if msg_id not in self.processed_messages:
                            # Get contact name
                            contact_name = self.get_contact_name()
                            
                            messages.append({
                                'contact': contact_name,
                                'text': last_message,
                                'timestamp': str(int(time.time())),
                                'id': msg_id
                            })
                            self.processed_messages.add(msg_id)
                            
            except:
                # Not in a conversation - look for unread chats
                unread_chats = self.driver.find_elements(
                    By.CSS_SELECTOR, 
                    "[data-testid='cell-frame-container']"
                )
                
                # Look for chats with unread indicators
                for chat in unread_chats[:5]:
                    try:
                        # Check for unread badge
                        unread_badge = chat.find_elements(By.CSS_SELECTOR, "[data-testid='icon-unread-count']")
                        
                        if unread_badge:
                            chat.click()
                            time.sleep(1)
                            
                            contact_name = self.get_contact_name()
                            chat_messages = self.get_chat_messages()
                            
                            for msg in chat_messages:
                                msg_id = f"{contact_name}_{msg['timestamp']}_{hash(msg['text'])}"
                                if msg_id not in self.processed_messages:
                                    messages.append({
                                        'contact': contact_name,
                                        'text': msg['text'],
                                        'timestamp': msg['timestamp'],
                                        'id': msg_id
                                    })
                                    self.processed_messages.add(msg_id)
                        
                    except Exception as e:
                        logger.error(f"Error processing chat: {e}")
                        continue
                    
        except Exception as e:
            logger.error(f"Error getting unread messages: {e}")
            
        return messages
    
    def get_contact_name(self) -> str:
        try:
            contact_element = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='conversation-header'] span[title]"))
            )
            return contact_element.get_attribute("title")
        except:
            return "Unknown Contact"
    
    def get_chat_messages(self) -> List[Dict[str, str]]:
        messages = []
        try:
            message_elements = self.driver.find_elements(
                By.CSS_SELECTOR,
                "[data-testid='msg-container'] [data-testid='conversation-msg-text']"
            )
            
            for msg_elem in message_elements[-5:]:
                try:
                    text = msg_elem.text.strip()
                    if text:
                        timestamp = str(int(time.time()))
                        messages.append({
                            'text': text,
                            'timestamp': timestamp
                        })
                except Exception as e:
                    logger.error(f"Error extracting message text: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error getting chat messages: {e}")
            
        return messages
    
    def send_message(self, contact_name: str, message: str) -> bool:
        try:
            search_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='chat-list-search']"))
            )
            search_box.clear()
            search_box.send_keys(contact_name)
            time.sleep(2)
            
            contact = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, f"[title='{contact_name}']"))
            )
            contact.click()
            time.sleep(1)
            
            message_box = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']"))
            )
            message_box.clear()
            message_box.send_keys(message)
            message_box.send_keys(Keys.ENTER)
            
            logger.info(f"Message sent to {contact_name}: {message}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send message to {contact_name}: {e}")
            return False
    
    def send_reply_to_current_chat(self, message: str) -> bool:
        try:
            # Find the message input box
            message_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
            
            # Click on the input box to focus it
            message_box.click()
            time.sleep(0.5)
            
            # Clear any existing text and send the message
            message_box.clear()
            message_box.send_keys(message)
            
            # Send the message by pressing Enter
            message_box.send_keys(Keys.ENTER)
            
            logger.info(f"Reply sent: {message}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send reply: {e}")
            
            # Try alternative method - look for send button
            try:
                message_box = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='conversation-compose-box-input']")
                message_box.click()
                message_box.clear()
                message_box.send_keys(message)
                
                # Try to find and click send button
                send_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='send']")
                send_button.click()
                
                logger.info(f"Reply sent via send button: {message}")
                return True
                
            except Exception as e2:
                logger.error(f"Alternative send method also failed: {e2}")
                return False
    
    def process_message(self, message_text: str) -> str:
        """Process incoming message and return appropriate response"""
        message_lower = message_text.lower().strip()
        
        logger.info(f" Processing message: '{message_text}'")
        
        # Greeting responses
        if any(word in message_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]):
            return "Hello!  Welcome to our hospital. How can I assist you today?\n\nYou can ask about:\n• Booking appointments\n• Hospital hours\n• Our location\n• Available doctors"
        
        # Appointment related
        elif any(word in message_lower for word in ["appointment", "book", "schedule", "visit", "doctor"]):
            return " I can help you book an appointment!\n\nPlease provide:\n1️ Your full name\n2️ Preferred date (DD/MM/YYYY)\n3️ Preferred time\n4️ Department you'd like to visit\n\nOr call us at: (555) 123-4567"
        
        # Cancellation/Changes
        elif any(word in message_lower for word in ["cancel", "reschedule", "change", "modify"]):
            return " I can help you with appointment changes.\n\nPlease provide:\n• Your appointment reference number\n• Or your name and current appointment date\n\nFor immediate assistance: (555) 123-4567"
        
        # Emergency
        elif any(word in message_lower for word in ["emergency", "urgent", "help", "pain", "911"]):
            return " EMERGENCY ALERT \n\nFor medical emergencies:\n• Call 911 immediately\n• Visit our Emergency Department\n• Address: 123 Hospital St, City\n\n24/7 Emergency Line: (555) 911-HELP"
        
        # Hospital hours
        elif any(word in message_lower for word in ["hours", "time", "open", "closed", "when"]):
            return " Hospital Hours:\n\n Emergency: 24/7\n General Clinic: Mon-Fri 8AM-6PM\n Specialist Clinic: Mon-Fri 9AM-5PM\n Saturday: 9AM-2PM\n Sunday: Emergency only"
        
        # Location
        elif any(word in message_lower for word in ["location", "address", "directions", "where"]):
            return " Hospital Location:\n\n City General Hospital\n 123 Hospital Street\n Downtown, State 12345\n\n Free parking available\n Bus routes: 15, 22, 45\n Call for directions: (555) 123-4567"
        
        # Doctors/Departments
        elif any(word in message_lower for word in ["specialist", "physician", "department"]):
            return " Our Medical Departments:\n\n Cardiology\n Orthopedics\n Pediatrics\n Gynecology\n General Medicine\n Dermatology\n Neurology\n\nWhich department interests you?"
        
        # Insurance/Payment
        elif any(word in message_lower for word in ["insurance", "payment", "cost", "price", "bill"]):
            return " Payment & Insurance:\n\n We accept most major insurance plans\n Payment plans available\n Insurance verification: (555) 123-BILL\n Online payment portal available\n\nFor specific coverage questions, please call our billing department."
        
        # Test responses for common words
        elif any(word in message_lower for word in ["test", "testing", "bot"]):
            return " Bot is working perfectly! \n\nI'm here to help with:\n• Appointments \n• Hospital info \n• Emergency assistance \n• General questions \n\nWhat can I help you with?"
        
        # Default response
        else:
            return f"Thank you for contacting City General Hospital! \n\nI received your message: '{message_text}'\n\nA representative will assist you shortly. For immediate assistance:\n Call: (555) 123-4567\n Visit: www.cityhospital.com\n\nHow else can I help you today?"
    
    def start_monitoring(self):
        try:
            logger.info(" Starting WhatsApp message monitoring...")
            logger.info(" Send a message to yourself to test the bot!")
            
            last_message_text = ""
            message_count = 0
            heartbeat_count = 0
            
            while self.is_logged_in:
                try:
                    heartbeat_count += 1
                    if heartbeat_count % 10 == 0:  # Every 30 seconds (10 * 3 seconds)
                        logger.info(f" Monitoring heartbeat #{heartbeat_count//10} - Bot is active")
                    
                    # Check if we're in a conversation - use working selectors from debug
                    input_selectors = [
                        "div[contenteditable='true'][data-tab='10']",  # Main message input
                        "div[contenteditable='true'][role='textbox']", # Alternative
                        "div[data-lexical-editor='true']",             # Lexical editor
                        "div[contenteditable='true']",                 # Fallback
                        "[role='textbox']"                             # Generic textbox
                    ]
                    
                    input_boxes = []
                    found_selector = None
                    
                    for selector in input_selectors:
                        try:
                            boxes = self.driver.find_elements(By.CSS_SELECTOR, selector)
                            # Filter for message input (not search box)
                            for box in boxes:
                                aria_label = box.get_attribute("aria-label") or ""
                                if "Type" in aria_label or "message" in aria_label.lower() or "data-tab" in box.get_attribute("outerHTML"):
                                    input_boxes = [box]
                                    found_selector = selector
                                    break
                            if input_boxes:
                                break
                        except:
                            continue
                    
                    if input_boxes:
                        logger.info(" Found input box - we're in a conversation")
                        # We're in a conversation - monitor for messages
                        try:
                            # Get all message bubbles (both sent and received)
                            message_bubbles = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='msg-container']")
                            logger.info(f" Found {len(message_bubbles)} message bubbles")
                            
                            if message_bubbles:
                                # Get the last message bubble
                                last_bubble = message_bubbles[-1]
                                
                                # Check if it's an incoming message (not from us)
                                is_incoming = "message-in" in last_bubble.get_attribute("class") or not last_bubble.find_elements(By.CSS_SELECTOR, "[data-testid='tail-out']")
                                
                                # Get message text
                                text_elements = last_bubble.find_elements(By.CSS_SELECTOR, "span.selectable-text")
                                if text_elements:
                                    current_message = text_elements[0].text.strip()
                                    
                                    # Log every message we see for debugging
                                    message_count += 1
                                    logger.info(f" Message #{message_count}: '{current_message}' | Incoming: {is_incoming}")
                                    
                                    # Process only new incoming messages that aren't bot responses
                                    if (is_incoming and 
                                        current_message != last_message_text and 
                                        current_message and 
                                        len(current_message) > 0 and
                                        "" not in current_message and
                                        not current_message.startswith("Hello! Welcome")):
                                        
                                        last_message_text = current_message
                                        
                                        logger.info(f" NEW INCOMING MESSAGE: {current_message}")
                                        
                                        # Generate response
                                        response = self.process_message(current_message)
                                        logger.info(f" Sending response: {response}")
                                        
                                        # Send reply
                                        try:
                                            input_box = input_boxes[0]
                                            input_box.click()
                                            time.sleep(0.5)
                                            
                                            # Clear and send message
                                            input_box.clear()
                                            input_box.send_keys(f"🤖 {response}")
                                            input_box.send_keys(Keys.ENTER)
                                            
                                            logger.info(" Reply sent successfully!")
                                            time.sleep(2)  # Wait before next check
                                            
                                        except Exception as send_error:
                                            logger.error(f" Failed to send reply: {send_error}")
                                    
                                    elif not is_incoming:
                                        logger.info(f" Outgoing message ignored: {current_message}")
                                    else:
                                        logger.info(f" Message already processed or is bot response")
                            else:
                                logger.info("No message text found in bubble")
                                
                        except Exception as msg_error:
                            logger.info(f"Error processing messages: {msg_error}")
                    else:
                        # Not in a conversation
                        logger.info(" No input box found - not in a conversation")
                        logger.info(" Please open a chat in WhatsApp Web to start monitoring")
                    
                    time.sleep(3)  # Check every 3 seconds
                    
                except Exception as e:
                    logger.error(f"Error in monitoring loop: {e}")
                    time.sleep(5)
                    
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Fatal error in monitoring: {e}")
        finally:
            logger.info("Closing WhatsApp monitoring...")
            self.close()
    
    def close(self):
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed successfully")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {e}")

def main():
    """Main function for testing WhatsApp bot"""
    print(" WhatsApp Hospital Bot - Test Mode")
    print("=" * 50)
    
    whatsapp = WhatsAppSelenium(headless=False)
    
    try:
        print("🔧 Setting up Chrome driver...")
        whatsapp.setup_driver()
        
        print("🌐 Opening WhatsApp Web...")
        whatsapp.open_whatsapp_web()
        
        print("📱 Waiting for QR code scan...")
        whatsapp.wait_for_qr_scan()
        
        print("✅ WhatsApp connected successfully!")
        print("💬 Now monitoring for messages...")
        print("📝 Send yourself a message to test the bot!")
        print("🛑 Press Ctrl+C to stop")
        
        whatsapp.start_monitoring()
        
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        logger.error(f"❌ Application error: {e}")
        print(f"❌ Error: {e}")
    finally:
        print("🔄 Cleaning up...")
        whatsapp.close()
        print("✅ Done!")

if __name__ == "__main__":
    main()