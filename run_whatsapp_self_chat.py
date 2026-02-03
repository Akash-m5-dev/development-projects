#!/usr/bin/env python3
"""
WhatsApp bot optimized for self-chat testing
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.whatsapp_selenium_db_integrated import WhatsAppBot
from selenium.webdriver.common.by import By
import time
import logging

logger = logging.getLogger(__name__)

class SelfChatBot(WhatsAppBot):
    def __init__(self):
        super().__init__(auto_respond=True)
        self.self_chat_mode = True
    
    def is_incoming_message_simple(self, message_element):
        """Simplified incoming message detection for self-chat"""
        try:
            # Get message text first
            text = self.get_message_text(message_element)
            
            # Skip bot messages
            if text.startswith("[BOT]"):
                return False
            
            # Skip empty messages
            if not text or len(text.strip()) == 0:
                return False
            
            # Skip very long messages (likely bot responses)
            if len(text) > 300:
                return False
            
            # Skip messages with status emojis (likely bot responses)
            if text.startswith(("✅", "❌", "📋", "🎉", "🔍", "👨‍⚕️", "📅", "🕐", "🩺")):
                return False
            
            # For self-chat, we'll use a simple heuristic:
            # If the message is short and doesn't look like a bot response, treat as incoming
            return True
            
        except Exception as e:
            logger.debug(f"Error in simple message detection: {e}")
            return False
    
    def monitor_messages_self_chat(self):
        """Self-chat optimized message monitoring"""
        logger.info("🔍 Starting SELF-CHAT message monitoring...")
        logger.info("💡 Optimized for testing with yourself")
        
        while self.is_logged_in:
            try:
                input_box = self.find_input_box()
                
                if input_box:
                    messages = self.get_messages()
                    
                    if messages:
                        # Only check the last message to avoid processing old ones
                        last_message = messages[-1]
                        text = self.get_message_text(last_message)
                        is_incoming = self.is_incoming_message_simple(last_message)
                        
                        logger.info(f"📱 Last Message: '{text}' | Incoming: {is_incoming}")
                        
                        message_id = f"{text}_{int(time.time() / 5)}"  # Shorter time window
                        
                        should_process = (
                            is_incoming and 
                            text != self.last_message and 
                            message_id not in self.processed_messages and
                            text and 
                            len(text.strip()) > 0
                        )
                        
                        if should_process and self.auto_respond:
                            self.last_message = text
                            self.processed_messages.add(message_id)
                            logger.info(f"🔥 PROCESSING: {text}")
                            
                            # Get contact and process
                            contact_phone = self.get_contact_phone()
                            self.current_contact_phone = contact_phone
                            
                            if self.db_service:
                                response = self.process_message_with_db(text, contact_phone)
                            else:
                                response = self.process_message_basic(text)
                            
                            logger.info(f"🤖 RESPONSE: {response[:100]}...")
                            
                            if self.send_message(response):
                                time.sleep(2)  # Short delay
                        
                        elif should_process:
                            logger.info(f"🔇 DETECTED (no auto-respond): {text}")
                            self.last_message = text
                            self.processed_messages.add(message_id)
                
                else:
                    logger.info("❌ Not in conversation - please open a chat")
                
                time.sleep(3)  # Check every 3 seconds
                
            except Exception as e:
                logger.error(f"❌ Error in self-chat monitoring: {e}")
                time.sleep(3)

def main():
    print("💬 WhatsApp Hospital Bot - SELF-CHAT MODE")
    print("=" * 50)
    print("🎯 Optimized for testing with yourself")
    print("📝 Simple message detection for self-chat")
    print("💡 Type simple messages like 'hello' or 'book appointment'")
    print()
    
    bot = SelfChatBot()
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        bot.monitor_messages_self_chat()
        
    except KeyboardInterrupt:
        print("\n🛑 Self-chat bot stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()