#!/usr/bin/env python3
"""
Appointment Reminder Scheduler using APScheduler
Runs every minute to check for upcoming appointments and send WhatsApp reminders
"""

import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from services.database_service import DatabaseService
from services.whatsapp_selenium_db_integrated import WhatsAppBot
import time
import signal
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reminder_scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AppointmentReminderScheduler:
    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.db_service = DatabaseService()
        self.whatsapp_service = None
        self.is_running = False
        
    def initialize_whatsapp(self):
        """Initialize WhatsApp service"""
        try:
            logger.info("Initializing WhatsApp service...")
            self.whatsapp_service = WhatsAppBot()
            self.whatsapp_service.setup_driver()
            self.whatsapp_service.open_whatsapp()
            logger.info("WhatsApp service initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize WhatsApp service: {e}")
            return False
    
    def format_reminder_message(self, appointment):
        """Format reminder message for appointment"""
        appointment_time = appointment.appointment_date.strftime("%I:%M %p")
        appointment_date = appointment.appointment_date.strftime("%B %d, %Y")
        
        message = f"""🏥 *Appointment Reminder*

Hello {appointment.patient.first_name}!

You have an upcoming appointment:

📅 *Date:* {appointment_date}
🕐 *Time:* {appointment_time}
👨‍⚕️ *Doctor:* Dr. {appointment.doctor.full_name}
🏥 *Clinic:* {appointment.clinic.name}
📍 *Address:* {appointment.clinic.address}

Please arrive 15 minutes early for check-in.

To reschedule or cancel, please call us at {appointment.clinic.phone}

Thank you!"""
        
        return message
    
    def send_appointment_reminders(self):
        """Main function to check and send appointment reminders"""
        try:
            logger.info("Checking for appointments requiring reminders...")
            
            # Get appointments in the next 24 hours that haven't had reminders sent
            upcoming_appointments = self.db_service.get_upcoming_appointments_for_reminders(24)
            
            if not upcoming_appointments:
                logger.info("No appointments requiring reminders found")
                return
            
            logger.info(f"Found {len(upcoming_appointments)} appointments requiring reminders")
            
            # Check if WhatsApp service is available
            if not self.whatsapp_service or not self.whatsapp_service.is_logged_in:
                logger.warning("WhatsApp service not available, attempting to reconnect...")
                if not self.initialize_whatsapp():
                    logger.error("Failed to initialize WhatsApp service, skipping reminders")
                    return
            
            reminders_sent = 0
            
            for appointment in upcoming_appointments:
                try:
                    # Check if appointment is within reminder window (24 hours)
                    time_until_appointment = appointment.appointment_date - datetime.now()
                    
                    if time_until_appointment.total_seconds() <= 24 * 3600:  # 24 hours
                        patient = appointment.patient
                        
                        # Use WhatsApp number if available, otherwise use phone
                        contact_number = patient.whatsapp_number or patient.phone
                        
                        if not contact_number:
                            logger.warning(f"No contact number for patient {patient.full_name}")
                            continue
                        
                        # Format reminder message
                        message = self.format_reminder_message(appointment)
                        
                        # Send WhatsApp message
                        if self.whatsapp_service.send_message(contact_number, message):
                            # Mark reminder as sent
                            self.db_service.mark_reminder_sent(appointment.id)
                            reminders_sent += 1
                            
                            logger.info(f"Reminder sent to {patient.full_name} for appointment on {appointment.appointment_date}")
                            
                            # Small delay between messages to avoid being flagged as spam
                            time.sleep(2)
                        else:
                            logger.error(f"Failed to send reminder to {patient.full_name}")
                    
                except Exception as e:
                    logger.error(f"Error processing reminder for appointment {appointment.id}: {e}")
                    continue
            
            logger.info(f"Successfully sent {reminders_sent} appointment reminders")
            
        except Exception as e:
            logger.error(f"Error in send_appointment_reminders: {e}")
    
    def start_scheduler(self):
        """Start the appointment reminder scheduler"""
        try:
            logger.info("Starting Appointment Reminder Scheduler...")
            
            # Initialize WhatsApp service
            if not self.initialize_whatsapp():
                logger.error("Failed to initialize WhatsApp service. Exiting.")
                return
            
            # Start WhatsApp message monitoring in a separate thread
            import threading
            monitoring_thread = threading.Thread(
                target=self.whatsapp_service.monitor_messages,
                daemon=True
            )
            monitoring_thread.start()
            logger.info("WhatsApp message monitoring started")
            
            # Add job to run every minute for appointment reminders
            self.scheduler.add_job(
                func=self.send_appointment_reminders,
                trigger=IntervalTrigger(minutes=1),
                id='appointment_reminders',
                name='Send Appointment Reminders',
                replace_existing=True
            )
            
            # Set up signal handlers for graceful shutdown
            signal.signal(signal.SIGINT, self.signal_handler)
            signal.signal(signal.SIGTERM, self.signal_handler)
            
            self.is_running = True
            logger.info("Scheduler started. Running every minute...")
            logger.info("WhatsApp bot is now monitoring for messages!")
            
            # Start the scheduler
            self.scheduler.start()
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            self.cleanup()
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}. Shutting down gracefully...")
        self.stop_scheduler()
    
    def stop_scheduler(self):
        """Stop the scheduler and cleanup resources"""
        try:
            if self.scheduler.running:
                logger.info("Stopping scheduler...")
                self.scheduler.shutdown(wait=True)
            
            self.cleanup()
            logger.info("Scheduler stopped successfully")
            
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")
        finally:
            sys.exit(0)
    
    def cleanup(self):
        """Cleanup resources"""
        try:
            if self.whatsapp_service:
                self.whatsapp_service.close()
            
            if self.db_service:
                self.db_service.close()
                
            self.is_running = False
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

def main():
    """Main function to run the reminder scheduler"""
    logger.info("Initializing Appointment Reminder Scheduler...")
    
    scheduler = AppointmentReminderScheduler()
    
    try:
        scheduler.start_scheduler()
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
    finally:
        scheduler.cleanup()

if __name__ == "__main__":
    main()