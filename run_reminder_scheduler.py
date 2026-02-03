#!/usr/bin/env python3
"""
Simple runner script for the appointment reminder scheduler
"""

from appointment_reminder_scheduler import AppointmentReminderScheduler
import logging

if __name__ == "__main__":
    print("Starting Appointment Reminder Scheduler...")
    print("Make sure to scan the WhatsApp QR code when prompted")
    print("Scheduler will check for appointments every minute")
    print("Press Ctrl+C to stop\n")
    
    scheduler = AppointmentReminderScheduler()
    
    try:
        scheduler.start_scheduler()
    except KeyboardInterrupt:
        print("\nScheduler stopped by user")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        scheduler.cleanup()