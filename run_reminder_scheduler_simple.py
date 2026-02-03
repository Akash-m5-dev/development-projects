#!/usr/bin/env python3
"""
Simplified reminder scheduler that works without Chrome issues
"""

import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from services.database_service import DatabaseService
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

class SimpleReminderScheduler:
    def __init__(self):
        self.scheduler = BlockingScheduler()
        self.db_service = DatabaseService()
        self.is_running = False
        
    def format_reminder_message(self, appointment):
        """Format reminder message for appointment"""
        appointment_time = appointment.appointment_date.strftime("%I:%M %p")
        appointment_date = appointment.appointment_date.strftime("%B %d, %Y")
        
        message = f"""APPOINTMENT REMINDER

Hello {appointment.patient.first_name}!

You have an upcoming appointment:

Date: {appointment_date}
Time: {appointment_time}
Doctor: Dr. {appointment.doctor.full_name}
Clinic: {appointment.clinic.name}
Address: {appointment.clinic.address}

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
            
            reminders_processed = 0
            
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
                        
                        # For now, just log the reminder (since WhatsApp Web has issues)
                        # In production, you would send via WhatsApp API or other service
                        logger.info(f"REMINDER TO SEND:")
                        logger.info(f"Patient: {patient.full_name}")
                        logger.info(f"Phone: {contact_number}")
                        logger.info(f"Appointment: {appointment.appointment_date}")
                        logger.info(f"Message: {message}")
                        logger.info("-" * 50)
                        
                        # Mark reminder as sent
                        self.db_service.mark_reminder_sent(appointment.id)
                        reminders_processed += 1
                        
                        # Small delay between processing
                        time.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Error processing reminder for appointment {appointment.id}: {e}")
                    continue
            
            logger.info(f"Successfully processed {reminders_processed} appointment reminders")
            
        except Exception as e:
            logger.error(f"Error in send_appointment_reminders: {e}")
    
    def start_scheduler(self):
        """Start the appointment reminder scheduler"""
        try:
            logger.info("Starting Simple Appointment Reminder Scheduler...")
            logger.info("NOTE: WhatsApp integration disabled due to Chrome issues")
            logger.info("Reminders will be logged to console and file")
            
            # Add job to run every minute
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
            logger.info("Press Ctrl+C to stop")
            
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
            if self.db_service:
                self.db_service.close()
                
            self.is_running = False
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

def main():
    """Main function to run the reminder scheduler"""
    logger.info("Initializing Simple Appointment Reminder Scheduler...")
    
    scheduler = SimpleReminderScheduler()
    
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