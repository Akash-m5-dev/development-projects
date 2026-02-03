#!/usr/bin/env python3
"""
Test WhatsApp functionality with the reminder scheduler setup
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.whatsapp_selenium_db_integrated import WhatsAppBot
import time

def main():
    print("🧪 Testing WhatsApp with Scheduler Setup")
    print("=" * 50)
    print("📝 This mimics how the reminder scheduler uses WhatsApp")
    print("💬 Type 'hello', 'show doctors', or 'book appointment'")
    print("🛑 Press Ctrl+C to stop")
    print()
    
    bot = WhatsAppBot(auto_respond=True)
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        
        print("✅ Bot ready! Messages will be processed even in self-chat...")
        
        # Monitor messages like the scheduler does
        while bot.is_logged_in:
            try:
                input_box = bot.find_input_box()
                
                if input_box:
                    messages = bot.get_messages()
                    print(f"📊 Found {len(messages)} messages")
                    
                    if messages:
                        # Check last few messages
                        for msg in messages[-3:]:
                            text = bot.get_message_text(msg)
                            is_incoming = bot.is_incoming_message(msg)
                            
                            print(f"📱 Message: '{text}' | Incoming: {is_incoming}")
                            
                            message_id = f"{text}_{int(time.time() / 10)}"
                            
                            should_process = (
                                is_incoming and 
                                text != bot.last_message and 
                                message_id not in bot.processed_messages and
                                text and 
                                len(text.strip()) > 0 and
                                "[BOT]" not in text and
                                len(text) < 300
                            )
                            
                            if should_process:
                                bot.last_message = text
                                bot.processed_messages.add(message_id)
                                print(f"🔥 PROCESSING: {text}")
                                
                                # Get contact and process with database
                                contact_phone = bot.get_contact_phone()
                                bot.current_contact_phone = contact_phone
                                
                                if bot.db_service:
                                    response = bot.process_message_with_db(text, contact_phone)
                                else:
                                    response = bot.process_message_basic(text)
                                
                                print(f"🤖 RESPONSE: {response[:100]}...")
                                
                                if bot.send_message(response):
                                    time.sleep(3)
                                
                                break
                else:
                    print("❌ Not in conversation - please open a chat")
                
                time.sleep(5)
                
            except KeyboardInterrupt:
                print("\n🛑 Test stopped")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(5)
        
    except Exception as e:
        print(f"❌ Setup error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()