#!/usr/bin/env python3
"""
Diagnose WhatsApp message detection issues
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.whatsapp_selenium_db_integrated import WhatsAppBot
import time

class DiagnosticBot(WhatsAppBot):
    def __init__(self):
        super().__init__(auto_respond=False)
    
    def diagnose_messages(self):
        """Detailed diagnosis of message detection"""
        print("🔍 DIAGNOSTIC MODE: Analyzing WhatsApp message structure")
        print("📝 Send a message in WhatsApp to see detailed analysis")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 70)
        
        while self.is_logged_in:
            try:
                input_box = self.find_input_box()
                
                if input_box:
                    messages = self.get_messages()
                    
                    if messages:
                        print(f"\n📊 Found {len(messages)} total message elements")
                        
                        # Analyze last 3 messages in detail
                        for i, msg in enumerate(messages[-3:], 1):
                            print(f"\n🔍 MESSAGE {i} ANALYSIS:")
                            print("-" * 40)
                            
                            # Get basic info
                            text = self.get_message_text(msg)
                            classes = msg.get_attribute("class") or ""
                            
                            print(f"📝 Text: '{text}'")
                            print(f"🏷️  Classes: '{classes}'")
                            
                            # Check parent element
                            try:
                                parent = msg.find_element(By.XPATH, "..")
                                parent_classes = parent.get_attribute("class") or ""
                                print(f"👆 Parent Classes: '{parent_classes}'")
                            except:
                                print("👆 Parent: Not found")
                            
                            # Check for tail elements
                            tail_elements = msg.find_elements(By.CSS_SELECTOR, "[data-testid*='tail']")
                            if tail_elements:
                                for j, tail in enumerate(tail_elements):
                                    tail_classes = tail.get_attribute("class") or ""
                                    tail_testid = tail.get_attribute("data-testid") or ""
                                    print(f"🔖 Tail {j+1}: testid='{tail_testid}', classes='{tail_classes}'")
                            else:
                                print("🔖 Tail: None found")
                            
                            # Check our detection logic
                            is_incoming = self.is_incoming_message(msg)
                            print(f"📥 Detected as: {'INCOMING' if is_incoming else 'OUTGOING'}")
                            
                            # Check if it would be processed
                            message_id = f"{text}_{int(time.time() / 10)}"
                            should_process = (
                                is_incoming and 
                                text != self.last_message and 
                                message_id not in self.processed_messages and
                                text and 
                                len(text.strip()) > 0 and
                                "[BOT]" not in text and
                                not text.startswith("✅") and
                                not text.startswith("❌") and
                                not text.startswith("📋") and
                                len(text) < 500
                            )
                            
                            print(f"🔥 Would Process: {'YES' if should_process else 'NO'}")
                            
                            if should_process:
                                self.last_message = text
                                self.processed_messages.add(message_id)
                                print("✅ Marked as processed")
                            
                            # Check individual filter conditions
                            print(f"   - is_incoming: {is_incoming}")
                            print(f"   - not last_message: {text != self.last_message}")
                            print(f"   - not processed: {message_id not in self.processed_messages}")
                            print(f"   - has text: {bool(text and len(text.strip()) > 0)}")
                            print(f"   - no [BOT]: {'[BOT]' not in text}")
                            print(f"   - no status emoji: {not text.startswith(('✅', '❌', '📋'))}")
                            print(f"   - length ok: {len(text) < 500}")
                            
                else:
                    print("❌ Not in conversation - please open a chat")
                
                time.sleep(2)
                
            except KeyboardInterrupt:
                print("\n🛑 Diagnostic stopped")
                break
            except Exception as e:
                print(f"❌ Error in diagnostic: {e}")
                time.sleep(2)

def main():
    print("🩺 WhatsApp Message Detection Diagnostic")
    print("=" * 50)
    
    bot = DiagnosticBot()
    
    try:
        bot.setup_driver()
        bot.open_whatsapp()
        bot.diagnose_messages()
        
    except KeyboardInterrupt:
        print("\n🛑 Diagnostic stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        bot.close()

if __name__ == "__main__":
    main()