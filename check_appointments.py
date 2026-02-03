#!/usr/bin/env python3
"""
Check appointments in the database
"""

from datetime import datetime, timedelta
from services.database_service import DatabaseService
from models import Appointment, Patient, Doctor, Clinic

def check_all_appointments():
    """Check all appointments in database"""
    print("📅 All Appointments in Database:")
    print("=" * 50)
    
    db_service = DatabaseService()
    db = db_service.db
    
    try:
        appointments = db.query(Appointment).order_by(Appointment.appointment_date).all()
        
        if not appointments:
            print("No appointments found in database")
            return
        
        now = datetime.now()
        
        for appointment in appointments:
            time_diff = appointment.appointment_date - now
            
            if time_diff.total_seconds() > 0:
                hours_until = time_diff.total_seconds() / 3600
                status_icon = "🔮 Future"
                time_desc = f"in {hours_until:.1f} hours"
            else:
                hours_ago = abs(time_diff.total_seconds()) / 3600
                status_icon = "📅 Past"
                time_desc = f"{hours_ago:.1f} hours ago"
            
            reminder_status = "✅ Sent" if appointment.reminder_sent else "⏰ Pending"
            
            print(f"{status_icon} {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Patient: {appointment.patient.full_name}")
            print(f"   Doctor: {appointment.doctor.full_name}")
            print(f"   Phone: {appointment.patient.whatsapp_number or appointment.patient.phone}")
            print(f"   Status: {appointment.status.value}")
            print(f"   Time: {time_desc}")
            print(f"   Reminder: {reminder_status}")
            print(f"   Reason: {appointment.reason}")
            print()
            
    except Exception as e:
        print(f"❌ Error checking appointments: {e}")
    finally:
        db_service.close()

def check_reminder_eligible():
    """Check appointments eligible for reminders"""
    print("⏰ Appointments Eligible for Reminders (Next 24 Hours):")
    print("=" * 60)
    
    db_service = DatabaseService()
    
    try:
        upcoming = db_service.get_upcoming_appointments_for_reminders(24)
        
        if not upcoming:
            print("No appointments eligible for reminders")
            print("(Looking for appointments in next 24 hours that haven't had reminders sent)")
            return
        
        for appointment in upcoming:
            time_until = appointment.appointment_date - datetime.now()
            hours = time_until.total_seconds() / 3600
            
            print(f"📋 {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')}")
            print(f"   Patient: {appointment.patient.full_name}")
            print(f"   Doctor: {appointment.doctor.full_name}")
            print(f"   Phone: {appointment.patient.whatsapp_number or appointment.patient.phone}")
            print(f"   Hours until: {hours:.1f}")
            print(f"   Status: {appointment.status.value}")
            print()
            
    except Exception as e:
        print(f"❌ Error checking reminder-eligible appointments: {e}")
    finally:
        db_service.close()

def main():
    """Main function"""
    print("🏥 Hospital Appointment Checker")
    print("=" * 40)
    
    check_all_appointments()
    print("\n" + "=" * 60 + "\n")
    check_reminder_eligible()
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()