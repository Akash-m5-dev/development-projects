#!/usr/bin/env python3
"""
Quick test to see if WhatsApp message detection works
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.whatsapp_selenium_db_integrated import WhatsAppBot
import time

def main():
    print("⚡ Quick WhatsApp Test")
    print("=" * 30)
    print("📝 Type 'test' in WhatsApp")
    print("🛑 Press Ctrl+C to stop")
    print()
    
    bot = WhatsAppBot(auto_respond=True)
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        
        print("✅ Ready! Type 'test' in WhatsApp...")
        
        # Force self-chat mode for testing
        for i in range(20):  # Check 20 times
            try:
                input_box = bot.find_input_box()
                
                if input_box:
                    messages = bot.get_messages()
                    
                    if messages:
                        last_msg = messages[-1]
                        text = bot.get_message_text(last_msg)
                        
                        # Force treat as incoming if it's a simple test message
                        if text and text.lower() in ['test', 'hello', 'hi', 'show doctors', 'book appointment']:
                            print(f"🔥 FOUND TEST MESSAGE: '{text}'")
                            
                            if text != bot.last_message:
                                bot.last_message = text
                                
                                # Simple response
                                if 'test' in text.lower():
                                    response = "✅ Test successful! Bot is working. Try 'show doctors' or 'book appointment'."
                                elif 'hello' in text.lower() or 'hi' in text.lower():
                                    response = "👋 Hello! I'm the hospital bot. Try 'show doctors' or 'book appointment'."
                                elif 'doctor' in text.lower():
                                    response = "👨‍⚕️ Here are our doctors: Dr. Smith (Cardiology), Dr. Johnson (Pediatrics). Say 'book appointment' to schedule."
                                elif 'book' in text.lower():
                                    response = "📅 Great! I'll help you book an appointment. What's your name?"
                                else:
                                    response = f"I received: '{text}'. Try 'test', 'show doctors', or 'book appointment'."
                                
                                print(f"🤖 SENDING: {response}")
                                bot.send_message(response)
                                time.sleep(2)
                                break
                
                print(f"⏳ Checking... ({i+1}/20)")
                time.sleep(3)
                
            except KeyboardInterrupt:
                print("\n🛑 Test stopped")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                time.sleep(3)
        
        print("✅ Test completed!")
        
    except Exception as e:
        print(f"❌ Setup error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()