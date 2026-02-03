#!/usr/bin/env python3
"""
WhatsApp Bot with Database Integration
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
import time
import logging
from pathlib import Path
from services.database_service_simple import SimpleDatabaseService
from datetime import datetime
import os
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppBot:
    def __init__(self, auto_respond=True):
        self.driver = None
        self.is_logged_in = False
        self.last_message = ""
        self.processed_messages = set()
        self.db_service = None
        self.current_contact_phone = None
        self.auto_respond = auto_respond  # Option to disable auto-responses
        
        # Booking state management
        self.booking_sessions = {}  # Store booking sessions by phone number
        
    def initialize_database(self):
        """Initialize database connection"""
        try:
            self.db_service = SimpleDatabaseService()
            logger.info("✅ Database connection initialized")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            return False
        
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
        
        # Initialize database
        self.initialize_database()
        
        # Wait for login
        input("📱 Please scan QR code, OPEN A CHAT, and press Enter when ready...")
        self.is_logged_in = True
        logger.info("✅ WhatsApp connected!")
    
    def find_input_box(self):
        """Find the message input box using working selectors"""
        selectors = [
            "div[contenteditable='true'][data-tab='10']",
            "div[contenteditable='true'][role='textbox']",
            "div[data-lexical-editor='true']"
        ]
        
        for selector in selectors:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for elem in elements:
                    aria_label = elem.get_attribute("aria-label") or ""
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
            
            return message_element.text.strip()
        except:
            return ""
    
    def is_group_chat(self):
        """Check if current chat is a group chat"""
        try:
            # Look for group indicators in the header
            header_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-header']")
            if header_elements:
                header_text = header_elements[0].text.lower()
                # Group chats often have participant counts or group indicators
                if any(indicator in header_text for indicator in ['participants', 'members', 'group']):
                    return True
            
            # Check for group info icon or multiple participant indicators
            group_indicators = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='group-info'], [aria-label*='group'], [title*='group']")
            if group_indicators:
                return True
            
            # Check URL for group chat indicators
            current_url = self.driver.current_url
            if 'group' in current_url.lower():
                return True
                
            return False
        except:
            return False
    
    def is_incoming_message(self, message_element):
        """Check if message is incoming (not sent by bot)"""
        try:
            # First, check message text for obvious bot indicators
            message_text = self.get_message_text(message_element)
            if message_text.startswith("[BOT]"):
                return False  # This is definitely our bot message
            
            # Skip empty messages
            if not message_text or len(message_text.strip()) == 0:
                return False
            
            # Skip very long messages (likely bot responses)
            if len(message_text) > 300:
                return False
            
            # Skip messages with multiple status emojis (likely bot responses)
            status_emojis = ["✅", "❌", "📋", "🎉", "🔍", "👨‍⚕️", "📅", "🕐", "🩺", "💡", "📱", "🏥"]
            if any(message_text.startswith(emoji) for emoji in status_emojis):
                return False
            
            # Check if we're in a group chat
            is_group_chat = self.is_group_chat()
            
            classes = message_element.get_attribute("class") or ""
            
            # For group chats, treat all non-bot messages as incoming
            if is_group_chat:
                # In groups, process any message that doesn't look like a bot response
                if (not message_text.startswith("[BOT]") and 
                    len(message_text) < 200 and
                    not any(emoji in message_text for emoji in ["✅", "❌", "📋", "🎉"])):
                    return True
                return False
            
            # For direct chats, use original logic
            
            # Check for clear outgoing message indicators
            if "message-out" in classes:
                # SPECIAL CASE: For self-chat testing, treat short non-bot messages as incoming
                if (len(message_text) < 50 and 
                    not message_text.startswith("[BOT]") and
                    not any(emoji in message_text for emoji in ["✅", "❌", "📋", "🎉"])):
                    return True  # Treat as incoming for self-chat testing
                return False  # Normal outgoing message
            
            # Check for clear incoming message indicators  
            if "message-in" in classes:
                return True  # This is an incoming message
            
            # Additional checks for message direction
            try:
                parent = message_element.find_element(By.XPATH, "..")
                parent_classes = parent.get_attribute("class") or ""
                if "message-out" in parent_classes:
                    # Same self-chat logic for parent classes
                    if (len(message_text) < 50 and 
                        not message_text.startswith("[BOT]") and
                        not any(emoji in message_text for emoji in ["✅", "❌", "📋", "🎉"])):
                        return True
                    return False
                elif "message-in" in parent_classes:
                    return True
            except:
                pass
            
            # Look for tail indicators (message direction)
            tail_elements = message_element.find_elements(By.CSS_SELECTOR, "[data-testid*='tail']")
            for tail in tail_elements:
                tail_classes = tail.get_attribute("class") or ""
                tail_testid = tail.get_attribute("data-testid") or ""
                if "tail-out" in tail_classes or "tail-out" in tail_testid:
                    # Self-chat logic for tail elements too
                    if (len(message_text) < 50 and 
                        not message_text.startswith("[BOT]") and
                        not any(emoji in message_text for emoji in ["✅", "❌", "📋", "🎉"])):
                        return True
                    return False  # Outgoing message
                elif "tail-in" in tail_classes or "tail-in" in tail_testid:
                    return True   # Incoming message
            
            # Fallback: For self-chat testing, use simple heuristics
            # If message is short and doesn't look like a bot response, treat as incoming
            if (len(message_text) < 100 and 
                not any(char in message_text for char in ["**", "📋", "🎉"]) and
                not message_text.startswith("[BOT]")):
                return True
            
            # Default to incoming for safety (better to process than miss)
            return True
            
        except Exception as e:
            logger.debug(f"Error checking message direction: {e}")
            return True
    
    def get_contact_phone(self):
        """Try to extract phone number from current chat"""
        try:
            contact_elements = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='conversation-header'] span[title]")
            if contact_elements:
                contact_info = contact_elements[0].get_attribute("title")
                phone_match = re.search(r'[\+]?[1-9]?[0-9]{7,15}', contact_info)
                if phone_match:
                    return phone_match.group()
            return "unknown_contact"
        except:
            return "unknown_contact"
    
    def process_message_with_db(self, text, contact_phone=None):
        """Process message with database integration"""
        try:
            # Log incoming message
            if self.db_service and contact_phone:
                self.db_service.save_message_log(contact_phone, text, "incoming")
            
            # Get patient info if phone number available
            patient = None
            if self.db_service and contact_phone and contact_phone != "unknown_contact":
                patient = self.db_service.get_patient_by_phone(contact_phone)
            
            # Generate response
            response = self.process_message_enhanced(text, patient)
            
            # Log outgoing message
            if self.db_service and contact_phone:
                self.db_service.save_message_log(contact_phone, response, "outgoing")
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing message with DB: {e}")
            return self.process_message_basic(text)
    
    def process_message_enhanced(self, text, patient=None):
        """Enhanced message processing with patient context and database queries"""
        text_lower = text.lower().strip()
        
        # Check if user is in a booking session
        if self.current_contact_phone and self.current_contact_phone in self.booking_sessions:
            return self.handle_booking_session(text, patient, self.current_contact_phone)
        
        # Appointment booking - Check FIRST before other appointment queries
        if any(phrase in text_lower for phrase in [
            "book appointment", "schedule appointment", "need appointment", "want appointment",
            "make appointment", "get appointment", "appointment booking", "book doctor",
            "see doctor", "visit doctor", "consultation", "checkup"
        ]) or (any(word in text_lower for word in ["book", "schedule", "make"]) and "appointment" in text_lower):
            return self.handle_appointment_booking(text, patient, self.current_contact_phone)
        
        # Database query responses - Check these AFTER booking
        # Use more flexible matching with key words
        if (("doctor" in text_lower and any(word in text_lower for word in ["show", "list", "all", "available"])) and 
            not any(word in text_lower for word in ["clinic", "patient", "appointment"])):
            return self.get_doctors_list(text_lower)
        
        elif (("appointment" in text_lower or "appointments" in text_lower) and 
              any(word in text_lower for word in ["show", "list", "my", "all"]) and
              not any(word in text_lower for word in ["book", "schedule"])):
            return self.get_appointments_list(patient)
        
        elif (("patient" in text_lower and any(word in text_lower for word in ["show", "list", "all"])) and
              not any(word in text_lower for word in ["doctor", "clinic", "appointment"])):
            return self.get_patients_list()
        
        elif (("clinic" in text_lower or "department" in text_lower) and 
              any(word in text_lower for word in ["show", "list", "all"]) and
              not any(word in text_lower for word in ["doctor", "patient", "appointment"])):
            return self.get_clinics_list()
        
        elif any(phrase in text_lower for phrase in ["search doctor", "find doctor", "doctor search"]):
            return self.search_doctors(text_lower)
        
        # Specialty-specific doctor queries
        elif any(phrase in text_lower for phrase in ["cardiologist", "heart doctor", "cardiology doctors", "cardiology"]):
            return self.get_doctors_by_specialty("cardiology")
        
        elif any(phrase in text_lower for phrase in ["orthopedic", "bone doctor", "orthopedics doctors", "orthopedics"]):
            return self.get_doctors_by_specialty("orthopedics")
        
        elif any(phrase in text_lower for phrase in ["pediatric", "child doctor", "pediatrics doctors", "pediatrics"]):
            return self.get_doctors_by_specialty("pediatrics")
        
        elif any(phrase in text_lower for phrase in ["dermatologist", "skin doctor", "dermatology doctors", "dermatology"]):
            return self.get_doctors_by_specialty("dermatology")
        
        elif any(phrase in text_lower for phrase in ["neurologist", "brain doctor", "neurology doctors", "neurology"]):
            return self.get_doctors_by_specialty("neurology")
        
        elif any(phrase in text_lower for phrase in ["gynecologist", "lady doctor", "gynecology doctors", "gynecology"]):
            return self.get_doctors_by_specialty("gynecology")
        
        # Personalized greeting
        elif any(word in text_lower for word in ["hello", "hi", "hey", "good morning", "good afternoon"]):
            if patient:
                return f"Hello {patient.first_name}! Welcome back to City General Hospital. How can I assist you today?\n\n💡 Try: 'show all doctors', 'my appointments', 'book appointment'"
            else:
                return "Hello! Welcome to City General Hospital. How can I assist you today?\n\n💡 Try: 'show all doctors', 'list appointments', 'book appointment'"
        
        # My appointments - patient-specific
        elif any(phrase in text_lower for phrase in ["my appointment", "check appointment"]):
            if patient and self.db_service:
                try:
                    appointments = self.db_service.get_patient_appointments(patient.id, upcoming_only=True)
                    if appointments:
                        apt = appointments[0]
                        # Handle datetime field
                        if apt.get('appointment_date_only'):
                            apt_date = apt['appointment_date_only'].strftime("%d/%m/%Y")
                            apt_time = apt['appointment_time_only'].strftime("%I:%M %p")
                        else:
                            apt_datetime = apt['appointment_date']
                            apt_date = apt_datetime.strftime("%d/%m/%Y")
                            apt_time = apt_datetime.strftime("%I:%M %p")
                        
                        return f"Your next appointment: {apt_date} at {apt_time} with Dr. {apt['doctor_first_name']} {apt['doctor_last_name']}. Call (555) 123-4567 to modify."
                    else:
                        return f"Hello {patient.first_name}! No upcoming appointments found. Call (555) 123-4567 to book."
                except:
                    pass
            return "To check appointments, call (555) 123-4567 with your details."
        
        # Hours
        elif any(word in text_lower for word in ["hours", "time", "open", "closed"]):
            return "Hospital Hours: Emergency 24/7, General Mon-Fri 8AM-6PM, Specialist Mon-Fri 9AM-5PM, Sat 9AM-2PM"
        
        # Location
        elif any(word in text_lower for word in ["location", "address", "directions", "where"]):
            return "City General Hospital, 123 Hospital Street, Downtown, State 12345. Free parking. Call (555) 123-4567"
        
        # Departments - Updated to avoid conflict with "show all doctors"
        elif any(phrase in text_lower for phrase in ["departments", "department list"]) and not any(word in text_lower for word in ["show", "all", "doctors"]):
            return "Departments: Cardiology, Orthopedics, Pediatrics, Gynecology, General Medicine, Dermatology, Neurology"
        
        # Emergency
        elif any(word in text_lower for word in ["emergency", "urgent", "pain"]):
            return "EMERGENCY: Call 911 immediately or visit Emergency Dept at 123 Hospital St. 24/7 Line: (555) 911-HELP"
        
        # Test
        elif any(word in text_lower for word in ["test", "bot"]):
            db_status = "connected" if self.db_service else "disconnected"
            patient_info = f"Patient: {patient.first_name}" if patient else "Patient: Unknown"
            return f"Bot working! Database: {db_status}. {patient_info}. Ready to help!\n\n💡 Try: 'show all doctors', 'my appointments'"
        
        # Default
        else:
            if patient:
                return f"Hello {patient.first_name}! I received your message. Call (555) 123-4567 for assistance.\n\n💡 Try: 'show all doctors', 'my appointments', 'book appointment'"
            return f"Thank you for your message. Call (555) 123-4567 for assistance.\n\n💡 Try: 'show all doctors', 'list appointments', 'book appointment'"
    
    def process_message_basic(self, text):
        """Basic fallback processing"""
        return self.process_message_enhanced(text, None)
    
    def send_message(self, contact_name_or_text, message=None):
        """Send a message - supports both single text and contact+message"""
        try:
            # Handle both calling patterns
            if message is None:
                # Called with just text: send_message(text)
                text_to_send = contact_name_or_text
            else:
                # Called with contact and message: send_message(contact, message)
                contact_number = contact_name_or_text
                text_to_send = message
                
                # Try to switch to contact if provided
                if contact_number and contact_number != "unknown_contact":
                    logger.info(f"Attempting to send to contact: {contact_number}")
                    # For now, just log the contact - actual contact switching would need more implementation
            
            input_box = self.find_input_box()
            if not input_box:
                logger.error("No input box found - not in a conversation")
                return False
            
            input_box.click()
            time.sleep(0.5)
            input_box.clear()
            
            # Clean text for ChromeDriver
            clean_text = text_to_send.encode('ascii', 'ignore').decode('ascii')
            if not clean_text.strip():
                clean_text = "Bot response"
            
            message_to_send = f"[BOT] {clean_text}"
            input_box.send_keys(message_to_send)
            input_box.send_keys(Keys.ENTER)
            
            logger.info(f"✅ Sent: {message_to_send}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send: {e}")
            return False
    
    def monitor_messages(self):
        """Main monitoring loop"""
        logger.info("🔍 Starting message monitoring with database integration...")
        
        while self.is_logged_in:
            try:
                input_box = self.find_input_box()
                
                if input_box:
                    logger.info("✅ In conversation - monitoring messages")
                    
                    messages = self.get_messages()
                    logger.info(f"📊 Found {len(messages)} messages")
                    
                    if messages:
                        for msg in messages[-3:]:
                            text = self.get_message_text(msg)
                            is_incoming = self.is_incoming_message(msg)
                            
                            logger.info(f"📱 Message: '{text}' | Incoming: {is_incoming}")
                            
                            message_id = f"{text}_{int(time.time() / 10)}"
                            
                            # Simplified filtering for better detection
                            should_process = (
                                is_incoming and 
                                text != self.last_message and 
                                message_id not in self.processed_messages and
                                text and 
                                len(text.strip()) > 0 and
                                "[BOT]" not in text and
                                len(text) < 300  # Reasonable message length
                            )
                            
                            if should_process:
                                self.last_message = text
                                self.processed_messages.add(message_id)
                                logger.info(f"🔥 NEW MESSAGE: {text}")
                                
                                # Add small delay before processing
                                time.sleep(1)
                                
                                # Get contact and process with database
                                contact_phone = self.get_contact_phone()
                                self.current_contact_phone = contact_phone  # Store for booking sessions
                                
                                if self.db_service:
                                    response = self.process_message_with_db(text, contact_phone)
                                else:
                                    response = self.process_message_basic(text)
                                
                                if self.send_message(response):
                                    time.sleep(3)  # Longer delay after sending
                                
                                break
                else:
                    logger.info("❌ Not in conversation - please open a chat")
                
                time.sleep(5)
                
            except Exception as e:
                logger.error(f"❌ Error in monitoring: {e}")
                time.sleep(5)
    
    def close(self):
        if self.db_service:
            self.db_service.close()
        if self.driver:
            try:
                self.driver.quit()
                logger.info("✅ Browser closed")
            except:
                pass
    
    def get_doctors_list(self, query=""):
        """Get list of all doctors or filtered by specialty"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for doctor information."
            
            # Check for specialty in query
            specialty = None
            if "cardio" in query or "heart" in query:
                specialty = "cardiology"
            elif "ortho" in query or "bone" in query:
                specialty = "orthopedics"
            elif "child" in query or "pediatric" in query:
                specialty = "pediatrics"
            elif "skin" in query or "dermat" in query:
                specialty = "dermatology"
            elif "brain" in query or "neuro" in query:
                specialty = "neurology"
            elif "lady" in query or "gynec" in query:
                specialty = "gynecology"
            
            if specialty:
                doctors = self.db_service.get_doctors_by_specialty(specialty)
                title = f"🏥 **{specialty.title()} Doctors:**"
            else:
                doctors = self.db_service.get_all_doctors(limit=10)
                title = "👨‍⚕️ **All Available Doctors:**"
            
            if doctors:
                doctors_text = f"{title}\n\n"
                for i, doctor in enumerate(doctors, 1):
                    specialty_display = doctor['specialty'].replace('_', ' ').title()
                    doctors_text += f"{i}. **Dr. {doctor['first_name']} {doctor['last_name']}**\n"
                    doctors_text += f"   🎓 {specialty_display}\n"
                    doctors_text += f"   💰 Fee: ₹{doctor['consultation_fee']}\n"
                    doctors_text += f"   📞 {doctor['phone']}\n\n"
                
                doctors_text += "💡 **To book:** Call (555) 123-4567 or say 'book appointment'"
                return doctors_text
            else:
                return f"❌ No doctors found. Call (555) 123-4567 for assistance."
                
        except Exception as e:
            logger.error(f"Error getting doctors list: {e}")
            return "❌ Unable to fetch doctors list. Call (555) 123-4567 for assistance."
    
    def get_doctors_by_specialty(self, specialty):
        """Get doctors by specialty"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for doctor information."
            
            doctors = self.db_service.get_doctors_by_specialty(specialty)
            
            if doctors:
                doctors_text = f"🏥 **{specialty.title()} Doctors:**\n\n"
                for i, doctor in enumerate(doctors, 1):
                    doctors_text += f"{i}. **Dr. {doctor['first_name']} {doctor['last_name']}**\n"
                    doctors_text += f"   💰 Fee: ₹{doctor['consultation_fee']}\n"
                    doctors_text += f"   📞 {doctor['phone']}\n"
                    doctors_text += f"   🏥 Main Hospital\n\n"
                
                doctors_text += "💡 **To book:** Call (555) 123-4567"
                return doctors_text
            else:
                return f"❌ No {specialty} doctors found. Call (555) 123-4567 for assistance."
                
        except Exception as e:
            logger.error(f"Error getting {specialty} doctors: {e}")
            return f"❌ Unable to fetch {specialty} doctors. Call (555) 123-4567 for assistance."
    
    def get_appointments_list(self, patient=None):
        """Get appointments list"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for appointment information."
            
            if patient:
                appointments = self.db_service.get_patient_appointments(patient['id'], upcoming_only=False)
                if appointments:
                    appointments_text = f"📋 **Your Appointments ({patient['first_name']}):**\n\n"
                    for i, apt in enumerate(appointments[:5], 1):
                        status_emoji = {"SCHEDULED": "📅", "CONFIRMED": "✅", "COMPLETED": "✔️", "CANCELLED": "❌"}.get(apt['status'], "📋")
                        # Handle datetime field
                        if apt.get('appointment_date_only'):
                            apt_date = apt['appointment_date_only'].strftime("%d/%m/%Y") if apt['appointment_date_only'] else "TBD"
                            apt_time = apt['appointment_time_only'].strftime("%I:%M %p") if apt['appointment_time_only'] else "TBD"
                        else:
                            # Fallback to full datetime
                            apt_datetime = apt['appointment_date']
                            apt_date = apt_datetime.strftime("%d/%m/%Y") if apt_datetime else "TBD"
                            apt_time = apt_datetime.strftime("%I:%M %p") if apt_datetime else "TBD"
                        
                        appointments_text += f"{i}. {status_emoji} **{apt['status']}**\n"
                        appointments_text += f"   👨‍⚕️ Dr. {apt['doctor_first_name']} {apt['doctor_last_name']}\n"
                        appointments_text += f"   📅 {apt_date} at {apt_time}\n\n"
                    return appointments_text
                else:
                    return f"📋 No appointments found for {patient['first_name']}. Would you like to book one?"
            else:
                return "📋 To view your appointments, please provide your registered phone number or call (555) 123-4567."
                
        except Exception as e:
            logger.error(f"Error getting appointments: {e}")
            return "❌ Unable to fetch appointments. Call (555) 123-4567 for assistance."
    
    def get_patients_list(self):
        """Get patients list (for staff use)"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for patient information."
            
            patients = self.db_service.get_all_patients(limit=10)
            
            if patients:
                patients_text = "👥 **Registered Patients:**\n\n"
                for i, patient in enumerate(patients, 1):
                    patients_text += f"{i}. **{patient['first_name']} {patient['last_name']}**\n"
                    patients_text += f"   📞 {patient['phone']}\n"
                    patients_text += f"   📧 {patient['email']}\n\n"
                
                patients_text += "💡 For patient details: Call (555) 123-4567"
                return patients_text
            else:
                return "👥 No patients found. Call (555) 123-4567 for assistance."
                
        except Exception as e:
            logger.error(f"Error getting patients: {e}")
            return "❌ Unable to fetch patients list. Call (555) 123-4567 for assistance."
    
    def get_clinics_list(self):
        """Get clinics/departments list"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for clinic information."
            
            clinics = self.db_service.get_all_clinics()
            
            if clinics:
                clinics_text = "🏥 **Available Clinics/Departments:**\n\n"
                for i, clinic in enumerate(clinics, 1):
                    clinics_text += f"{i}. **{clinic['name']}**\n"
                    clinics_text += f"   📍 {clinic['address']}\n"
                    clinics_text += f"   📞 {clinic['phone']}\n\n"
                
                clinics_text += "💡 To book appointment: Call (555) 123-4567"
                return clinics_text
            else:
                return "🏥 No clinics found. Call (555) 123-4567 for assistance."
                
        except Exception as e:
            logger.error(f"Error getting clinics: {e}")
            return "❌ Unable to fetch clinics list. Call (555) 123-4567 for assistance."
    
    def search_doctors(self, query):
        """Search doctors by name or specialty"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Database not connected. Call (555) 123-4567 for doctor information."
            
            # Extract doctor name from query (simple approach)
            words = query.split()
            doctor_name = None
            for word in words:
                if word.startswith("dr.") or (len(word) > 2 and word.isalpha()):
                    doctor_name = word.replace("dr.", "").strip()
                    break
            
            if doctor_name:
                doctors = self.db_service.search_doctors_by_name(doctor_name)
                if doctors:
                    doctors_text = f"🔍 **Search Results for '{doctor_name}':**\n\n"
                    for i, doctor in enumerate(doctors, 1):
                        specialty_display = doctor['specialty'].replace('_', ' ').title()
                        doctors_text += f"{i}. **Dr. {doctor['first_name']} {doctor['last_name']}**\n"
                        doctors_text += f"   🎓 {specialty_display}\n"
                        doctors_text += f"   💰 Fee: ₹{doctor['consultation_fee']}\n"
                        doctors_text += f"   📞 {doctor['phone']}\n\n"
                    
                    doctors_text += "💡 To book: Call (555) 123-4567"
                    return doctors_text
                else:
                    return f"❌ No doctors found for '{doctor_name}'. Try 'show all doctors' to browse."
            else:
                return "❌ Please specify doctor name to search. Example: 'search Dr. Smith'"
                
        except Exception as e:
            logger.error(f"Error searching doctors: {e}")
            return "❌ Unable to search doctors. Call (555) 123-4567 for assistance."
    
    def handle_appointment_booking(self, text, patient, phone):
        """Handle appointment booking initiation"""
        try:
            if not self.db_service or not self.db_service.connection:
                return "❌ Booking system unavailable. Call (555) 123-4567 to book your appointment."
            
            # Initialize booking session
            if phone not in self.booking_sessions:
                self.booking_sessions[phone] = {
                    'step': 'name',
                    'data': {},
                    'patient': patient
                }
            
            if patient:
                # Existing patient - skip name step
                self.booking_sessions[phone]['data']['patient_name'] = f"{patient['first_name']} {patient['last_name']}"
                self.booking_sessions[phone]['data']['patient_id'] = patient['id']
                self.booking_sessions[phone]['step'] = 'doctor'
                
                return f"Hello {patient['first_name']}! I'll help you book an appointment.\n\n" + \
                       "👨‍⚕️ **Step 1: Choose a doctor**\n\n" + \
                       "You can:\n" + \
                       "• Type doctor's name (e.g., 'Dr. Smith')\n" + \
                       "• Type specialty (e.g., 'cardiologist')\n" + \
                       "• Type 'show doctors' to see all\n\n" + \
                       "Which doctor would you like to see?"
            else:
                # New patient - start with name
                return "👋 **Welcome to City Hospital Appointment Booking!**\n\n" + \
                       "I'll help you book an appointment in a few simple steps.\n\n" + \
                       "👤 **Step 1: Your name**\n\n" + \
                       "Please tell me your full name:"
                       
        except Exception as e:
            logger.error(f"Error initiating booking: {e}")
            return "❌ Unable to start booking. Call (555) 123-4567 for assistance."
    
    def handle_booking_session(self, text, patient, phone):
        """Handle ongoing booking session"""
        try:
            if phone not in self.booking_sessions:
                return "❌ Booking session expired. Type 'book appointment' to start again."
            
            session = self.booking_sessions[phone]
            step = session['step']
            data = session['data']
            
            # Handle cancel
            if text.lower().strip() in ['cancel', 'stop', 'exit', 'quit']:
                del self.booking_sessions[phone]
                return "❌ **Booking cancelled.**\n\nType 'book appointment' anytime to start again."
            
            if step == 'name':
                return self.handle_name_step(text, session, phone)
            elif step == 'doctor':
                return self.handle_doctor_step(text, session, phone)
            elif step == 'date':
                return self.handle_date_step(text, session, phone)
            elif step == 'time':
                return self.handle_time_step(text, session, phone)
            elif step == 'symptoms':
                return self.handle_symptoms_step(text, session, phone)
            elif step == 'confirm':
                return self.handle_confirmation_step(text, session, phone)
            else:
                del self.booking_sessions[phone]
                return "❌ Booking session error. Type 'book appointment' to start again."
                
        except Exception as e:
            logger.error(f"Error in booking session: {e}")
            if phone in self.booking_sessions:
                del self.booking_sessions[phone]
            return "❌ Booking error. Type 'book appointment' to try again."
    
    def handle_name_step(self, text, session, phone):
        """Handle name input step"""
        name = text.strip()
        if len(name) < 2:
            return "❌ Please enter a valid name (at least 2 characters)."
        
        # Split name into first and last
        name_parts = name.split()
        first_name = name_parts[0]
        last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
        
        session['data']['patient_name'] = name
        session['data']['first_name'] = first_name
        session['data']['last_name'] = last_name
        session['step'] = 'doctor'
        
        return f"✅ **Name:** {name}\n\n" + \
               "👨‍⚕️ **Step 2: Choose a doctor**\n\n" + \
               "You can:\n" + \
               "• Type doctor's name (e.g., 'Dr. Smith')\n" + \
               "• Type specialty (e.g., 'cardiologist')\n" + \
               "• Type 'show doctors' to see all\n\n" + \
               "Which doctor would you like to see?"
    
    def handle_doctor_step(self, text, session, phone):
        """Handle doctor selection step"""
        text_lower = text.lower().strip()
        
        # Handle show doctors request
        if 'show doctors' in text_lower or 'list doctors' in text_lower:
            doctors_list = self.get_doctors_list()
            return doctors_list + "\n\n👆 **Choose a doctor from the list above** by typing their name or number."
        
        # Try to find doctor by name
        doctor = None
        
        # Check if it's a number (from the list)
        if text.strip().isdigit():
            try:
                doctors = self.db_service.get_all_doctors(limit=10)
                doctor_index = int(text.strip()) - 1
                if 0 <= doctor_index < len(doctors):
                    doctor = doctors[doctor_index]
            except:
                pass
        
        # Search by name if not found by number
        if not doctor:
            # Remove "Dr." prefix if present
            search_name = text_lower.replace('dr.', '').replace('doctor', '').strip()
            doctor = self.db_service.get_doctor_by_name(search_name)
        
        # Search by specialty if still not found
        if not doctor:
            specialty_doctors = self.db_service.get_doctors_by_specialty(text_lower)
            if specialty_doctors:
                doctor = specialty_doctors[0]  # Take first doctor of that specialty
        
        if doctor:
            session['data']['doctor'] = doctor
            session['data']['doctor_name'] = f"Dr. {doctor['first_name']} {doctor['last_name']}"
            session['step'] = 'date'
            
            return f"✅ **Doctor:** Dr. {doctor['first_name']} {doctor['last_name']}\n" + \
                   f"   🎓 {doctor['specialty'].replace('_', ' ').title()}\n" + \
                   f"   💰 Fee: ₹{doctor['consultation_fee']}\n\n" + \
                   "📅 **Step 3: Choose date**\n\n" + \
                   "Please enter your preferred date:\n" + \
                   "• Today\n" + \
                   "• Tomorrow\n" + \
                   "• Monday, Tuesday, etc.\n" + \
                   "• DD/MM/YYYY format\n\n" + \
                   "When would you like your appointment?"
        else:
            return f"❌ **Doctor '{text}' not found.**\n\n" + \
                   "💡 **Try:**\n" + \
                   "• 'show doctors' to see all available\n" + \
                   "• Doctor's name like 'Dr. Smith'\n" + \
                   "• Specialty like 'cardiologist'\n\n" + \
                   "Which doctor would you like to see?"
    
    def handle_date_step(self, text, session, phone):
        """Handle date selection step"""
        from datetime import datetime, timedelta
        
        text_lower = text.lower().strip()
        appointment_date = None
        
        try:
            # Parse common date formats
            if text_lower in ['today', 'aaj']:
                appointment_date = datetime.now().date()
            elif text_lower in ['tomorrow', 'kal']:
                appointment_date = (datetime.now() + timedelta(days=1)).date()
            elif text_lower in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']:
                # Find next occurrence of this weekday
                days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
                target_day = days.index(text_lower)
                current_day = datetime.now().weekday()
                days_ahead = (target_day - current_day) % 7
                if days_ahead == 0:
                    days_ahead = 7  # Next week if it's the same day
                appointment_date = (datetime.now() + timedelta(days=days_ahead)).date()
            else:
                # Try to parse DD/MM/YYYY or DD-MM-YYYY
                for fmt in ['%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y']:
                    try:
                        appointment_date = datetime.strptime(text, fmt).date()
                        break
                    except:
                        continue
            
            if appointment_date and appointment_date >= datetime.now().date():
                session['data']['appointment_date'] = appointment_date
                session['step'] = 'time'
                
                date_str = appointment_date.strftime('%A, %d %B %Y')
                return f"✅ **Date:** {date_str}\n\n" + \
                       "🕐 **Step 4: Choose time**\n\n" + \
                       "Available time slots:\n" + \
                       "• Morning: 9:00 AM, 10:00 AM, 11:00 AM\n" + \
                       "• Afternoon: 2:00 PM, 3:00 PM, 4:00 PM\n" + \
                       "• Evening: 5:00 PM, 6:00 PM, 7:00 PM\n\n" + \
                       "What time would you prefer?"
            else:
                return "❌ **Invalid date or date in the past.**\n\n" + \
                       "Please enter a valid future date:\n" + \
                       "• Today, Tomorrow\n" + \
                       "• Monday, Tuesday, etc.\n" + \
                       "• DD/MM/YYYY format\n\n" + \
                       "When would you like your appointment?"
                       
        except Exception as e:
            return "❌ **Invalid date format.**\n\n" + \
                   "Please enter date as:\n" + \
                   "• Today, Tomorrow\n" + \
                   "• Monday, Tuesday, etc.\n" + \
                   "• DD/MM/YYYY format\n\n" + \
                   "When would you like your appointment?"
    
    def handle_time_step(self, text, session, phone):
        """Handle time selection step"""
        import re
        
        text_lower = text.lower().strip()
        appointment_time = None
        
        # Parse time formats
        time_patterns = [
            (r'(\d{1,2}):(\d{2})\s*(am|pm)', lambda m: f"{m.group(1)}:{m.group(2)} {m.group(3).upper()}"),
            (r'(\d{1,2})\s*(am|pm)', lambda m: f"{m.group(1)}:00 {m.group(2).upper()}"),
            (r'(\d{1,2}):(\d{2})', lambda m: f"{m.group(1)}:{m.group(2)}"),
        ]
        
        for pattern, formatter in time_patterns:
            match = re.search(pattern, text_lower)
            if match:
                appointment_time = formatter(match)
                break
        
        # Handle common time expressions
        if not appointment_time:
            time_mapping = {
                'morning': '10:00 AM',
                'afternoon': '2:00 PM', 
                'evening': '5:00 PM',
                '9': '9:00 AM',
                '10': '10:00 AM',
                '11': '11:00 AM',
                '2': '2:00 PM',
                '3': '3:00 PM',
                '4': '4:00 PM',
                '5': '5:00 PM',
                '6': '6:00 PM',
                '7': '7:00 PM'
            }
            appointment_time = time_mapping.get(text_lower)
        
        if appointment_time:
            session['data']['appointment_time'] = appointment_time
            session['step'] = 'symptoms'
            
            return f"✅ **Time:** {appointment_time}\n\n" + \
                   "🩺 **Step 5: Reason for visit**\n\n" + \
                   "Please briefly describe:\n" + \
                   "• Your symptoms\n" + \
                   "• Reason for visit\n" + \
                   "• Type of consultation needed\n\n" + \
                   "Example: 'Chest pain', 'Routine checkup', 'Follow-up'\n\n" + \
                   "What brings you to see the doctor?"
        else:
            return "❌ **Invalid time format.**\n\n" + \
                   "Please enter time as:\n" + \
                   "• 10:00 AM, 2:30 PM\n" + \
                   "• 10 AM, 2 PM\n" + \
                   "• Morning, Afternoon, Evening\n\n" + \
                   "What time would you prefer?"
    
    def handle_symptoms_step(self, text, session, phone):
        """Handle symptoms/reason input step"""
        symptoms = text.strip()
        if len(symptoms) < 3:
            return "❌ Please provide a brief description (at least 3 characters)."
        
        session['data']['symptoms'] = symptoms
        session['step'] = 'confirm'
        
        # Show booking summary
        data = session['data']
        date_str = data['appointment_date'].strftime('%A, %d %B %Y')
        
        summary = f"📋 **Appointment Summary**\n\n" + \
                  f"👤 **Patient:** {data['patient_name']}\n" + \
                  f"👨‍⚕️ **Doctor:** {data['doctor_name']}\n" + \
                  f"📅 **Date:** {date_str}\n" + \
                  f"🕐 **Time:** {data['appointment_time']}\n" + \
                  f"🩺 **Reason:** {symptoms}\n" + \
                  f"💰 **Fee:** ₹{data['doctor']['consultation_fee']}\n\n" + \
                  f"✅ **Type 'CONFIRM' to book this appointment**\n" + \
                  f"❌ **Type 'CANCEL' to cancel**\n" + \
                  f"✏️ **Type 'EDIT' to make changes**"
        
        return summary
    
    def handle_confirmation_step(self, text, session, phone):
        """Handle final confirmation step"""
        text_lower = text.lower().strip()
        
        if text_lower in ['confirm', 'yes', 'book', 'ok']:
            return self.create_appointment_booking(session, phone)
        elif text_lower in ['cancel', 'no']:
            del self.booking_sessions[phone]
            return "❌ **Booking cancelled.**\n\nType 'book appointment' anytime to start again."
        elif text_lower in ['edit', 'change']:
            session['step'] = 'doctor'  # Go back to doctor selection
            return "✏️ **Let's make changes...**\n\n" + \
                   "👨‍⚕️ **Choose a different doctor:**\n\n" + \
                   "You can:\n" + \
                   "• Type doctor's name (e.g., 'Dr. Smith')\n" + \
                   "• Type specialty (e.g., 'cardiologist')\n" + \
                   "• Type 'show doctors' to see all\n\n" + \
                   "Which doctor would you like to see?"
        else:
            return "❓ **Please respond with:**\n" + \
                   "✅ **CONFIRM** - to book the appointment\n" + \
                   "❌ **CANCEL** - to cancel booking\n" + \
                   "✏️ **EDIT** - to make changes"
    
    def create_appointment_booking(self, session, phone):
        """Create the actual appointment in database"""
        try:
            data = session['data']
            
            # Create patient if new
            patient_id = data.get('patient_id')
            if not patient_id:
                patient_data = {
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'phone': phone
                }
                patient_id = self.db_service.create_patient(patient_data)
                if not patient_id:
                    return "❌ **Error creating patient record.** Call (555) 123-4567 for assistance."
            
            # Create appointment
            appointment_data = {
                'patient_id': patient_id,
                'doctor_id': data['doctor']['id'],
                'appointment_date': data['appointment_date'],
                'appointment_time': data['appointment_time'],
                'symptoms': data['symptoms'],
                'status': 'SCHEDULED'
            }
            
            appointment_id = self.db_service.create_appointment(appointment_data)
            
            if appointment_id:
                # Clear booking session
                del self.booking_sessions[phone]
                
                date_str = data['appointment_date'].strftime('%A, %d %B %Y')
                
                return f"🎉 **Appointment Booked Successfully!**\n\n" + \
                       f"📋 **Confirmation Details:**\n" + \
                       f"📝 **ID:** APT{appointment_id:04d}\n" + \
                       f"👤 **Patient:** {data['patient_name']}\n" + \
                       f"👨‍⚕️ **Doctor:** {data['doctor_name']}\n" + \
                       f"📅 **Date:** {date_str}\n" + \
                       f"🕐 **Time:** {data['appointment_time']}\n" + \
                       f"💰 **Fee:** ₹{data['doctor']['consultation_fee']}\n\n" + \
                       f"📱 **What's Next:**\n" + \
                       f"• You'll receive reminders before your appointment\n" + \
                       f"• Arrive 15 minutes early\n" + \
                       f"• Bring a valid ID\n\n" + \
                       f"📞 **Need help?** Call (555) 123-4567\n\n" + \
                       f"Thank you for choosing City Hospital! 🏥"
            else:
                return "❌ **Error booking appointment.** Call (555) 123-4567 for assistance."
                
        except Exception as e:
            logger.error(f"Error creating appointment: {e}")
            return "❌ **Booking failed.** Call (555) 123-4567 for assistance."

def main():
    print("🤖 WhatsApp Hospital Bot - Database Integrated")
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