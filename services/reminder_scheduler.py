from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import asyncio
import logging
from typing import List, Optional
from services.database_service import DatabaseService
from services.selenium_manager import SeleniumManager
from models.appointment import Appointment, AppointmentStatusEnum

logger = logging.getLogger(__name__)

class AppointmentReminderScheduler:
    def __init__(self, selenium_manager: SeleniumManager):
        self.scheduler = AsyncIOScheduler()
        self.selenium_manager = selenium_manager
        self.db_service = DatabaseService()
        self.is_running = False
        
    async def start_scheduler(self):
        try:
            self.scheduler.add_job(
                self.send_appointment_reminders,
                IntervalTrigger(minutes=1),
                id='appointment_reminders',
                name='Send Appointment Reminders',
                replace_existing=True
            )
            
            self.scheduler.add_job(
                self.send_daily_reminders,
                CronTrigger(hour=9, minute=0),
                id='daily_reminders',
                name='Send Daily Appointment Reminders',
                replace_existing=True
            )
            
            self.scheduler.add_job(
                self.cleanup_old_appointments,
                CronTrigger(hour=2, minute=0),
                id='cleanup_appointments',
                name='Cleanup Old Appointments',
                replace_existing=True
            )
            
            self.scheduler.start()
            self.is_running = True
            logger.info("Appointment reminder scheduler started")
            
        except Exception as e:
            logger.error(f"Failed to start scheduler: {e}")
            raise
    
    async def stop_scheduler(self):
        if self.scheduler.running:
            self.scheduler.shutdown()
        self.is_running = False
        self.db_service.close()
        logger.info("Appointment reminder scheduler stopped")
    
    async def send_appointment_reminders(self):
        try:
            logger.info("Checking for upcoming appointments to remind...")
            
            if not self.selenium_manager.is_selenium_ready():
                logger.warning("Selenium service not ready, skipping reminders")
                return
            
            upcoming_appointments = self.db_service.get_upcoming_appointments_for_reminders(hours_ahead=24)
            
            if not upcoming_appointments:
                logger.info("No appointments found for reminders")
                return
            
            logger.info(f"Found {len(upcoming_appointments)} appointments for reminders")
            
            for appointment in upcoming_appointments:
                try:
                    await self.send_reminder_message(appointment)
                    self.db_service.mark_reminder_sent(appointment.id)
                    await asyncio.sleep(2)
                    
                except Exception as e:
                    logger.error(f"Failed to send reminder for appointment {appointment.id}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Error in send_appointment_reminders: {e}")
    
    async def send_reminder_message(self, appointment: Appointment):
        try:
            patient = appointment.patient
            doctor = appointment.doctor
            clinic = appointment.clinic
            
            if not patient.whatsapp_number and not patient.phone:
                logger.warning(f"No WhatsApp number for patient {patient.id}")
                return
            
            contact_number = patient.whatsapp_number or patient.phone
            
            time_until = appointment.appointment_date - datetime.now()
            hours_until = int(time_until.total_seconds() / 3600)
            
            if hours_until <= 1:
                urgency = "in 1 hour"
            elif hours_until <= 24:
                urgency = f"in {hours_until} hours"
            else:
                days_until = int(hours_until / 24)
                urgency = f"in {days_until} day{'s' if days_until > 1 else ''}"
            
            reminder_message = self.create_reminder_message(
                patient_name=patient.first_name,
                doctor_name=doctor.full_name,
                appointment_date=appointment.appointment_date,
                clinic_name=clinic.name,
                clinic_address=clinic.address,
                urgency=urgency
            )
            
            success = await self.selenium_manager.send_message(contact_number, reminder_message)
            
            if success:
                logger.info(f"Reminder sent to {patient.full_name} ({contact_number})")
            else:
                logger.error(f"Failed to send reminder to {patient.full_name}")
                
        except Exception as e:
            logger.error(f"Error sending reminder message: {e}")
    
    def create_reminder_message(self, patient_name: str, doctor_name: str, 
                              appointment_date: datetime, clinic_name: str, 
                              clinic_address: str, urgency: str) -> str:
        
        formatted_date = appointment_date.strftime("%A, %B %d, %Y")
        formatted_time = appointment_date.strftime("%I:%M %p")
        
        message = f"""🏥 *Appointment Reminder*

Hello {patient_name},

This is a reminder that you have an appointment {urgency}:

📅 *Date:* {formatted_date}
🕐 *Time:* {formatted_time}
👨‍⚕️ *Doctor:* {doctor_name}
🏥 *Clinic:* {clinic_name}
📍 *Address:* {clinic_address}

Please arrive 15 minutes early for check-in.

If you need to reschedule or cancel, please reply to this message or call us.

Thank you!"""
        
        return message
    
    async def send_daily_reminders(self):
        try:
            logger.info("Sending daily appointment reminders...")
            
            if not self.selenium_manager.is_selenium_ready():
                logger.warning("Selenium service not ready, skipping daily reminders")
                return
            
            today = datetime.now().date()
            tomorrow = today + timedelta(days=1)
            
            today_appointments = self.get_appointments_for_date(today)
            tomorrow_appointments = self.get_appointments_for_date(tomorrow)
            
            if today_appointments:
                await self.send_daily_summary("today", today_appointments)
            
            if tomorrow_appointments:
                await self.send_daily_summary("tomorrow", tomorrow_appointments)
                
        except Exception as e:
            logger.error(f"Error in send_daily_reminders: {e}")
    
    def get_appointments_for_date(self, date) -> List[Appointment]:
        try:
            start_datetime = datetime.combine(date, datetime.min.time())
            end_datetime = datetime.combine(date, datetime.max.time())
            
            appointments = self.db_service.db.query(Appointment).filter(
                Appointment.appointment_date >= start_datetime,
                Appointment.appointment_date <= end_datetime,
                Appointment.status.in_([AppointmentStatusEnum.SCHEDULED, AppointmentStatusEnum.CONFIRMED])
            ).all()
            
            return appointments
            
        except Exception as e:
            logger.error(f"Error getting appointments for date {date}: {e}")
            return []
    
    async def send_daily_summary(self, day_name: str, appointments: List[Appointment]):
        try:
            for appointment in appointments:
                patient = appointment.patient
                contact_number = patient.whatsapp_number or patient.phone
                
                if not contact_number:
                    continue
                
                summary_message = self.create_daily_summary_message(day_name, appointment)
                
                await self.selenium_manager.send_message(contact_number, summary_message)
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"Error sending daily summary: {e}")
    
    def create_daily_summary_message(self, day_name: str, appointment: Appointment) -> str:
        formatted_time = appointment.appointment_date.strftime("%I:%M %p")
        
        message = f"""📋 *Appointment {day_name.title()}*

Hello {appointment.patient.first_name},

You have an appointment {day_name}:

🕐 *Time:* {formatted_time}
👨‍⚕️ *Doctor:* {appointment.doctor.full_name}
🏥 *Clinic:* {appointment.clinic.name}

Please be on time. Thank you!"""
        
        return message
    
    async def cleanup_old_appointments(self):
        try:
            logger.info("Cleaning up old appointments...")
            
            cutoff_date = datetime.now() - timedelta(days=30)
            
            old_appointments = self.db_service.db.query(Appointment).filter(
                Appointment.appointment_date < cutoff_date,
                Appointment.status.in_([AppointmentStatusEnum.COMPLETED, AppointmentStatusEnum.CANCELLED])
            ).all()
            
            for appointment in old_appointments:
                appointment.reminder_sent = True
            
            self.db_service.db.commit()
            
            logger.info(f"Cleaned up {len(old_appointments)} old appointments")
            
        except Exception as e:
            logger.error(f"Error in cleanup_old_appointments: {e}")
    
    async def send_custom_reminder(self, appointment_id: int, custom_message: str = None):
        try:
            appointment = self.db_service.db.query(Appointment).filter(
                Appointment.id == appointment_id
            ).first()
            
            if not appointment:
                logger.error(f"Appointment {appointment_id} not found")
                return False
            
            if custom_message:
                message = custom_message
            else:
                time_until = appointment.appointment_date - datetime.now()
                hours_until = int(time_until.total_seconds() / 3600)
                urgency = f"in {hours_until} hours" if hours_until > 0 else "now"
                
                message = self.create_reminder_message(
                    patient_name=appointment.patient.first_name,
                    doctor_name=appointment.doctor.full_name,
                    appointment_date=appointment.appointment_date,
                    clinic_name=appointment.clinic.name,
                    clinic_address=appointment.clinic.ad