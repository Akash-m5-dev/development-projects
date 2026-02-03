#!/usr/bin/env python3
"""
Simple test for message detection
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.whatsapp_selenium_db_integrated import WhatsAppBot
import time

def main():
    print("🧪 Simple Message Detection Test")
    print("=" * 40)
    print("📝 This will show basic message detection")
    print("💬 Send 'hello' in WhatsApp to test")
    print("🛑 Press Ctrl+C to stop")
    print()
    
    bot = WhatsAppBot(auto_respond=True)
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        
        print("✅ Bot ready! Send a message in WhatsApp...")
        
        # Simple monitoring loop
        while bot.is_logged_in:
            try:
                input_box = bot.find_input_box()
                
                if input_box:
                    messages = bot.get_messages()
                    
                    if messages:
                        # Check last message
                        last_msg = messages[-1]
                        text = bot.get_message_text(last_msg)
                        is_incoming = bot.is_incoming_message(last_msg)
                        
                        print(f"📱 Message: '{text}' | Incoming: {is_incoming}")
                        
                        # Simple processing
                        if (is_incoming and 
                            text and 
                            text != bot.last_message and
                            "[BOT]" not in text and
                            len(text) < 100):
                            
                            print(f"🔥 PROCESSING: {text}")
                            bot.last_message = text
                            
                            # Simple response
                            if "hello" in text.lower():
                                response = "Hello! I'm the hospital bot. Try 'book appointment' or 'show doctors'."
                            elif "book" in text.lower():
                                response = "Great! I'll help you book an appointment. What's your name?"
                            elif "doctor" in text.lower():
                                response = "Here are our available doctors: Dr. Smith (Cardiology), Dr. Johnson (Pediatrics)."
                            else:
                                response = f"I received: '{text}'. Try 'hello', 'book appointment', or 'show doctors'."
                            
                            print(f"🤖 SENDING: {response}")
                            bot.send_message(response)
                            time.sleep(2)
                
                time.sleep(3)
                
            except KeyboardInterrupt:
                print("\n🛑 Test stopped")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(3)
        
    except Exception as e:
        print(f"❌ Setup error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()