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
from services.database_service_mysql import DatabaseService
from datetime import datetime
import os
from dotenv import load_dotenv
import re

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppBot:
    def __init__(self):
        self.driver = None
        self.is_logged_in = False
        self.last_message = ""
        self.processed_messages = set()
        self.db_service = None
        self.current_contact_phone = None
        
    def initialize_database(self):
        """Initialize database connection"""
        try:
            self.db_service = DatabaseService()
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
    
    def is_incoming_message(self, message_element):
        """Check if message is incoming"""
        try:
            classes = message_element.get_attribute("class") or ""
            if "message-out" in classes:
                return True  # For self-chat testing
            return False
        except:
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
        
        # Database query responses - Check these FIRST before generic conditions
        if any(phrase in text_lower for phrase in ["show all doctors", "list doctors", "doctors list", "all doctors", "available doctors"]):
            return self.get_doctors_list(text_lower)
        
        elif any(phrase in text_lower for phrase in ["show appointments", "list appointments", "my appointments", "all appointments"]):
            return self.get_appointments_list(patient)
        
        elif any(phrase in text_lower for phrase in ["show patients", "list patients", "all patients"]):
            return self.get_patients_list()
        
        elif any(phrase in text_lower for phrase in ["show clinics", "list clinics", "all clinics", "departments"]):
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
                        apt_date = apt.appointment_date.strftime("%d/%m/%Y at %I:%M %p")
                        return f"Your next appointment: {apt_date} with Dr. {apt.doctor.first_name} {apt.doctor.last_name}. Call (555) 123-4567 to modify."
                    else:
                        return f"Hello {patient.first_name}! No upcoming appointments found. Call (555) 123-4567 to book."
                except:
                    pass
            return "To check appointments, call (555) 123-4567 with your details."
        
        # Appointment booking - Make this more specific to avoid conflicts
        elif any(phrase in text_lower for phrase in ["book appointment", "schedule appointment", "need appointment", "want appointment"]) or \
             (any(word in text_lower for word in ["appointment", "book", "schedule"]) and not any(word in text_lower for word in ["show", "list", "all", "doctors"])):
            if patient:
                return f"Hello {patient.first_name}! Call (555) 123-4567 to book your appointment or provide: date, time, department."
            return "I can help you book an appointment! Call (555) 123-4567 or provide: 1) Name 2) Date 3) Time 4) Department"
        
        # Hours
        elif any(word in text_lower for word in ["hours", "time", "open", "closed"]):
            return "Hospital Hours: Emergency 24/7, General Mon-Fri 8AM-6PM, Specialist Mon-Fri 9AM-5PM, Sat 9AM-2PM"
        
        # Location
        elif any(word in text_lower for word in ["location", "address", "directions", "where"]):
            return "City General Hospital, 123 Hospital Street, Downtown, State 12345. Free parking. Call (555) 123-4567"
        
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
    
    def get_doctors_list(self, query=""):
        """Get list of all doctors or filtered by specialty"""
        try:
            if not self.db_service:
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
                    specialty_display = doctor.specialty.value.replace('_', ' ').title()
                    doctors_text += f"{i}. **Dr. {doctor.first_name} {doctor.last_name}**\n"
                    doctors_text += f"   🎓 {specialty_display}\n"
                    doctors_text += f"   💰 Fee: ₹{doctor.consultation_fee}\n"
                    doctors_text += f"   📞 {doctor.phone}\n\n"
                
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
            if not self.db_service:
                return "❌ Database not connected. Call (555) 123-4567 for doctor information."
            
            doctors = self.db_service.get_doctors_by_specialty(specialty)
            
            if doctors:
                doctors_text = f"🏥 **{specialty.title()} Doctors:**\n\n"
                for i, doctor in enumerate(doctors, 1):
                    doctors_text += f"{i}. **Dr. {doctor.first_name} {doctor.last_name}**\n"
                    doctors_text += f"   💰 Fee: ₹{doctor.consultation_fee}\n"
                    doctors_text += f"   📞 {doctor.phone}\n"
                    doctors_text += f"   🏥 {doctor.clinic.name if doctor.clinic else 'Main Hospital'}\n\n"
                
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
            if not self.db_service:
                return "❌ Database not connected. Call (555) 123-4567 for appointment information."
            
            if patient:
                appointments = self.db_service.get_patient_appointments(patient.id, upcoming_only=False)
                if appointments:
                    appointments_text = f"📋 **Your Appointments ({patient.first_name}):**\n\n"
                    for i, apt in enumerate(appointments[:5], 1):
                        status_emoji = {"SCHEDULED": "📅", "CONFIRMED": "✅", "COMPLETED": "✔️", "CANCELLED": "❌"}.get(apt.status, "📋")
                        apt_date = apt.appointment_date.strftime("%d/%m/%Y")
                        apt_time = apt.appointment_time.strftime("%I:%M %p") if apt.appointment_time else "TBD"
                        appointments_text += f"{i}. {status_emoji} **{apt.status}**\n"
                        appointments_text += f"   👨‍⚕️ Dr. {apt.doctor.first_name} {apt.doctor.last_name}\n"
                        appointments_text += f"   📅 {apt_date} at {apt_time}\n\n"
                    return appointments_text
                else:
                    return f"📋 No appointments found for {patient.first_name}. Would you like to book one?"
            else:
                return "📋 To view your appointments, please provide your registered phone number or call (555) 123-4567."
                
        except Exception as e:
            logger.error(f"Error getting appointments: {e}")
            return "❌ Unable to fetch appointments. Call (555) 123-4567 for assistance."
    
    def get_patients_list(self):
        """Get patients list (for staff use)"""
        try:
            if not self.db_service:
                return "❌ Database not connected. Call (555) 123-4567 for patient information."
            
            patients = self.db_service.get_all_patients(limit=10)
            
            if patients:
                patients_text = "👥 **Registered Patients:**\n\n"
                for i, patient in enumerate(patients, 1):
                    patients_text += f"{i}. **{patient.first_name} {patient.last_name}**\n"
                    patients_text += f"   📞 {patient.phone}\n"
                    patients_text += f"   📧 {patient.email}\n\n"
                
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
            if not self.db_service:
                return "❌ Database not connected. Call (555) 123-4567 for clinic information."
            
            clinics = self.db_service.get_all_clinics()
            
            if clinics:
                clinics_text = "🏥 **Available Clinics/Departments:**\n\n"
                for i, clinic in enumerate(clinics, 1):
                    doctor_count = len(clinic.doctors) if clinic.doctors else 0
                    clinics_text += f"{i}. **{clinic.name}**\n"
                    clinics_text += f"   📍 {clinic.address}\n"
                    clinics_text += f"   📞 {clinic.phone}\n"
                    clinics_text += f"   👨‍⚕️ {doctor_count} doctors\n\n"
                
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
            if not self.db_service:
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
                        specialty_display = doctor.specialty.value.replace('_', ' ').title()
                        doctors_text += f"{i}. **Dr. {doctor.first_name} {doctor.last_name}**\n"
                        doctors_text += f"   🎓 {specialty_display}\n"
                        doctors_text += f"   💰 Fee: ₹{doctor.consultation_fee}\n"
                        doctors_text += f"   📞 {doctor.phone}\n\n"
                    
                    doctors_text += "💡 To book: Call (555) 123-4567"
                    return doctors_text
                else:
                    return f"❌ No doctors found for '{doctor_name}'. Try 'show all doctors' to browse."
            else:
                return "❌ Please specify doctor name to search. Example: 'search Dr. Smith'"
                
        except Exception as e:
            logger.error(f"Error searching doctors: {e}")
            return "❌ Unable to search doctors. Call (555) 123-4567 for assistance."
    
    def process_message_basic(self, text):
        """Basic fallback processing"""
        return self.process_message_enhanced(text, None)
    
    def send_message(self, text):
        """Send a message"""
        try:
            input_box = self.find_input_box()
            if not input_box:
                return False
            
            input_box.click()
            time.sleep(0.5)
            input_box.clear()
            
            # Clean text for ChromeDriver
            clean_text = text.encode('ascii', 'ignore').decode('ascii')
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
                            
                            if (is_incoming and 
                                text != self.last_message and 
                                message_id not in self.processed_messages and
                                text and 
                                "[BOT]" not in text):
                                
                                self.last_message = text
                                self.processed_messages.add(message_id)
                                logger.info(f"🔥 NEW MESSAGE: {text}")
                                
                                # Get contact and process with database
                                contact_phone = self.get_contact_phone()
                                
                                if self.db_service:
                                    response = self.process_message_with_db(text, contact_phone)
                                else:
                                    response = self.process_message_basic(text)
                                
                                if self.send_message(response):
                                    time.sleep(5)
                                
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