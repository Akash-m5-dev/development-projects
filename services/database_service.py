from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from database import get_db_session
from models import Clinic, Doctor, Patient, Appointment, MessageLog
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum
from models.doctor import SpecialtyEnum
from models.message_log import MessageTypeEnum
from datetime import datetime, date, timedelta
from typing import List, Optional

class DatabaseService:
    def __init__(self):
        self.db: Session = get_db_session()
    
    def close(self):
        if self.db:
            self.db.close()
    
    def create_patient(self, patient_data: dict) -> Patient:
        patient = Patient(**patient_data)
        self.db.add(patient)
        self.db.commit()
        self.db.refresh(patient)
        return patient
    
    def get_patient_by_phone(self, phone: str) -> Optional[Patient]:
        return self.db.query(Patient).filter(
            or_(Patient.phone == phone, Patient.whatsapp_number == phone)
        ).first()
    
    def get_patient_by_id(self, patient_id: int) -> Optional[Patient]:
        return self.db.query(Patient).filter(Patient.id == patient_id).first()
    
    def get_doctor_by_id(self, doctor_id: int) -> Optional[Doctor]:
        return self.db.query(Doctor).filter(Doctor.id == doctor_id).first()
    
    def get_doctors_by_specialty(self, specialty: SpecialtyEnum) -> List[Doctor]:
        return self.db.query(Doctor).filter(
            and_(Doctor.specialty == specialty, Doctor.is_active == True)
        ).all()
    
    def get_available_doctors(self, date: date = None) -> List[Doctor]:
        if date is None:
            date = datetime.now().date()
        
        return self.db.query(Doctor).filter(
            and_(Doctor.is_active == True, Doctor.is_available == True)
        ).all()
    
    def create_appointment(self, appointment_data: dict) -> Appointment:
        appointment = Appointment(**appointment_data)
        self.db.add(appointment)
        self.db.commit()
        self.db.refresh(appointment)
        return appointment
    
    def get_patient_appointments(self, patient_id: int, upcoming_only: bool = False) -> List[Appointment]:
        query = self.db.query(Appointment).filter(Appointment.patient_id == patient_id)
        
        if upcoming_only:
            query = query.filter(
                and_(
                    Appointment.appointment_date > datetime.now(),
                    Appointment.status.in_([AppointmentStatusEnum.SCHEDULED, AppointmentStatusEnum.CONFIRMED])
                )
            )
        
        return query.order_by(Appointment.appointment_date.desc()).all()
    
    def get_doctor_appointments(self, doctor_id: int, date: date = None) -> List[Appointment]:
        query = self.db.query(Appointment).filter(Appointment.doctor_id == doctor_id)
        
        if date:
            start_date = datetime.combine(date, datetime.min.time())
            end_date = datetime.combine(date, datetime.max.time())
            query = query.filter(
                and_(
                    Appointment.appointment_date >= start_date,
                    Appointment.appointment_date <= end_date
                )
            )
        
        return query.order_by(Appointment.appointment_date).all()
    
    def get_available_slots(self, doctor_id: int, date: date) -> List[datetime]:
        doctor = self.get_doctor_by_id(doctor_id)
        if not doctor:
            return []
        
        clinic = doctor.clinic
        start_time = datetime.combine(date, clinic.opening_time)
        end_time = datetime.combine(date, clinic.closing_time)
        
        existing_appointments = self.get_doctor_appointments(doctor_id, date)
        booked_slots = [apt.appointment_date for apt in existing_appointments 
                       if apt.status not in [AppointmentStatusEnum.CANCELLED]]
        
        available_slots = []
        current_time = start_time
        
        while current_time < end_time:
            if current_time not in booked_slots and current_time > datetime.now():
                available_slots.append(current_time)
            current_time += timedelta(minutes=30)
        
        return available_slots
    
    def cancel_appointment(self, appointment_id: int, reason: str = None) -> bool:
        appointment = self.db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if appointment:
            appointment.status = AppointmentStatusEnum.CANCELLED
            if reason:
                appointment.notes = f"Cancelled: {reason}"
            self.db.commit()
            return True
        return False
    
    def reschedule_appointment(self, appointment_id: int, new_datetime: datetime) -> bool:
        appointment = self.db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if appointment:
            appointment.appointment_date = new_datetime
            appointment.status = AppointmentStatusEnum.RESCHEDULED
            self.db.commit()
            return True
        return False
    
    def get_upcoming_appointments_for_reminders(self, hours_ahead: int = 24) -> List[Appointment]:
        reminder_time = datetime.now() + timedelta(hours=hours_ahead)
        
        return self.db.query(Appointment).filter(
            and_(
                Appointment.appointment_date <= reminder_time,
                Appointment.appointment_date > datetime.now(),
                Appointment.reminder_sent == False,
                Appointment.status.in_([AppointmentStatusEnum.SCHEDULED, AppointmentStatusEnum.CONFIRMED])
            )
        ).all()
    
    def mark_reminder_sent(self, appointment_id: int):
        appointment = self.db.query(Appointment).filter(Appointment.id == appointment_id).first()
        if appointment:
            appointment.reminder_sent = True
            self.db.commit()
    
    def search_patients(self, search_term: str) -> List[Patient]:
        return self.db.query(Patient).filter(
            or_(
                Patient.first_name.ilike(f"%{search_term}%"),
                Patient.last_name.ilike(f"%{search_term}%"),
                Patient.phone.ilike(f"%{search_term}%"),
                Patient.email.ilike(f"%{search_term}%")
            )
        ).all()
    
    def get_clinic_stats(self, clinic_id: int) -> dict:
        total_patients = self.db.query(Patient).count()
        total_doctors = self.db.query(Doctor).filter(Doctor.clinic_id == clinic_id).count()
        
        today = datetime.now().date()
        today_appointments = self.db.query(Appointment).filter(
            and_(
                Appointment.clinic_id == clinic_id,
                Appointment.appointment_date >= datetime.combine(today, datetime.min.time()),
                Appointment.appointment_date <= datetime.combine(today, datetime.max.time())
            )
        ).count()
        
        upcoming_appointments = self.db.query(Appointment).filter(
            and_(
                Appointment.clinic_id == clinic_id,
                Appointment.appointment_date > datetime.now(),
                Appointment.status.in_([AppointmentStatusEnum.SCHEDULED, AppointmentStatusEnum.CONFIRMED])
            )
        ).count()
        
        return {
            "total_patients": total_patients,
            "total_doctors": total_doctors,
            "today_appointments": today_appointments,
            "upcoming_appointments": upcoming_appointments
        }
    
    def save_message_log(self, phone_number: str, message_text: str, message_type: str):
        """Save message to conversation log"""
        try:
            message_type_enum = MessageTypeEnum.INCOMING if message_type == "incoming" else MessageTypeEnum.OUTGOING
            message_log = MessageLog(
                phone_number=phone_number,
                message_text=message_text,
                message_type=message_type_enum
            )
            self.db.add(message_log)
            self.db.commit()
        except Exception as e:
            print(f"Error saving message log: {e}")
            self.db.rollback()
    
    def get_conversation_history(self, phone_number: str, limit: int = 10) -> List[MessageLog]:
        """Get recent conversation history for a phone number"""
        return self.db.query(MessageLog).filter(
            MessageLog.phone_number == phone_number
        ).order_by(MessageLog.created_at.desc()).limit(limit).all()