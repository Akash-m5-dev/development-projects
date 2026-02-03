#!/usr/bin/env python3
"""
Create test appointments for testing the reminder system
"""

from datetime import datetime, timedelta
from services.database_service import DatabaseService
from models import Appointment, Patient, Doctor, Clinic
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum

def create_test_appointments():
    """Create test appointments for reminder testing"""
    print("Creating test appointments for reminder system...")
    
    db_service = DatabaseService()
    db = db_service.db
    
    try:
        # Get existing data
        patients = db.query(Patient).all()
        doctors = db.query(Doctor).all()
        clinics = db.query(Clinic).all()
        
        if not patients or not doctors or not clinics:
            print("❌ No sample data found. Run 'python sample_data.py' first.")
            return
        
        # Create appointments for testing reminders
        test_appointments = []
        
        # Appointment 1: In 2 hours (should trigger reminder)
        appointment1 = Appointment(
            appointment_date=datetime.now() + timedelta(hours=2),
            duration_minutes=30,
            status=AppointmentStatusEnum.SCHEDULED,
            appointment_type=AppointmentTypeEnum.CONSULTATION,
            reason="Test appointment - 2 hours from now",
            fee_amount=200,
            reminder_sent=False,
            patient_id=patients[0].id,
            doctor_id=doctors[0].id,
            clinic_id=clinics[0].id
        )
        test_appointments.append(appointment1)
        
        # Appointment 2: In 6 hours (should trigger reminder)
        appointment2 = Appointment(
            appointment_date=datetime.now() + timedelta(hours=6),
            duration_minutes=45,
            status=AppointmentStatusEnum.CONFIRMED,
            appointment_type=AppointmentTypeEnum.FOLLOW_UP,
            reason="Test appointment - 6 hours from now",
            fee_amount=150,
            reminder_sent=False,
            patient_id=patients[1].id,
            doctor_id=doctors[1].id,
            clinic_id=clinics[0].id
        )
        test_appointments.append(appointment2)
        
        # Appointment 3: In 12 hours (should trigger reminder)
        appointment3 = Appointment(
            appointment_date=datetime.now() + timedelta(hours=12),
            duration_minutes=60,
            status=AppointmentStatusEnum.SCHEDULED,
            appointment_type=AppointmentTypeEnum.ROUTINE_CHECKUP,
            reason="Test appointment - 12 hours from now",
            fee_amount=250,
            reminder_sent=False,
            patient_id=patients[2].id,
            doctor_id=doctors[2].id,
            clinic_id=clinics[0].id
        )
        test_appointments.append(appointment3)
        
        # Appointment 4: In 30 hours (should NOT trigger reminder - beyond 24h window)
        appointment4 = Appointment(
            appointment_date=datetime.now() + timedelta(hours=30),
            duration_minutes=30,
            status=AppointmentStatusEnum.SCHEDULED,
            appointment_type=AppointmentTypeEnum.CONSULTATION,
            reason="Test appointment - 30 hours from now (no reminder)",
            fee_amount=200,
            reminder_sent=False,
            patient_id=patients[0].id,
            doctor_id=doctors[0].id,
            clinic_id=clinics[0].id
        )
        test_appointments.append(appointment4)
        
        # Add appointments to database
        for appointment in test_appointments:
            db.add(appointment)
        
        db.commit()
        
        print("✅ Test appointments created successfully!")
        print(f"Created {len(test_appointments)} test appointments:")
        
        for i, appointment in enumerate(test_appointments, 1):
            time_until = appointment.appointment_date - datetime.now()
            hours = time_until.total_seconds() / 3600
            print(f"  {i}. {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')} - {appointment.patient.full_name} with {appointment.doctor.full_name} (in {hours:.1f} hours)")
        
        print(f"\n📋 Appointments 1-3 should trigger reminders (within 24 hours)")
        print(f"📋 Appointment 4 should NOT trigger reminder (beyond 24 hours)")
        print(f"\n⏰ Run the scheduler to see reminders: python run_reminder_scheduler_simple.py")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating test appointments: {e}")
    finally:
        db_service.close()

def show_upcoming_appointments():
    """Show all upcoming appointments"""
    print("\n📅 All upcoming appointments:")
    
    db_service = DatabaseService()
    
    try:
        upcoming = db_service.get_upcoming_appointments_for_reminders(48)  # Next 48 hours
        
        if not upcoming:
            print("No upcoming appointments found")
            return
        
        for appointment in upcoming:
            time_until = appointment.appointment_date - datetime.now()
            hours = time_until.total_seconds() / 3600
            reminder_status = "✅ Sent" if appointment.reminder_sent else "⏰ Pending"
            
            print(f"  • {appointment.appointment_date.strftime('%Y-%m-%d %H:%M')} - {appointment.patient.full_name}")
            print(f"    Doctor: {appointment.doctor.full_name}")
            print(f"    Phone: {appointment.patient.whatsapp_number or appointment.patient.phone}")
            print(f"    Time until: {hours:.1f} hours")
            print(f"    Reminder: {reminder_status}")
            print()
            
    except Exception as e:
        print(f"❌ Error showing appointments: {e}")
    finally:
        db_service.close()

def main():
    """Main function"""
    print("🏥 Test Appointment Creator for Reminder System")
    print("=" * 50)
    
    create_test_appointments()
    show_upcoming_appointments()
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()