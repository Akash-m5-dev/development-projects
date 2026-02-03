from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from database_mysql import get_db_session
from models import Clinic, Doctor, Patient, Appointment
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum
from models.doctor import SpecialtyEnum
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
    
    def save_message_log(self, phone: str, message: str, direction: str, timestamp: datetime = None):
        """Save message log to database (you can create a MessageLog model for this)"""
        # For now, just log to console
        # In production, create a MessageLog model and save to database
        log_time = timestamp or datetime.now()
        print(f"📝 [{log_time}] {direction.upper()} - {phone}: {message[:100]}...")
    
    def get_message_logs(self, phone: str = None, limit: int = 50) -> List[dict]:
        """Get message logs from database"""
        # For now, return empty list
        # In production, query MessageLog model
        return []
    
    def get_all_doctors(self, limit: int = None) -> List[Doctor]:
        """Get all active doctors"""
        query = self.db.query(Doctor).filter(Doctor.is_active == True)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_all_patients(self, limit: int = None) -> List[Patient]:
        """Get all patients"""
        query = self.db.query(Patient)
        if limit:
            query = query.limit(limit)
        return query.all()
    
    def get_all_clinics(self) -> List[Clinic]:
        """Get all clinics"""
        return self.db.query(Clinic).all()
    
    def search_doctors_by_name(self, name: str) -> List[Doctor]:
        """Search doctors by name"""
        return self.db.query(Doctor).filter(
            and_(
                or_(
                    Doctor.first_name.ilike(f"%{name}%"),
                    Doctor.last_name.ilike(f"%{name}%")
                ),
                Doctor.is_active == True
            )
        ).all()
    
    def get_doctors_by_specialty(self, specialty: str) -> List[Doctor]:
        """Get doctors by specialty string"""
        # Convert string to enum
        specialty_mapping = {
            'cardiology': SpecialtyEnum.CARDIOLOGY,
            'cardiologist': SpecialtyEnum.CARDIOLOGY,
            'heart': SpecialtyEnum.CARDIOLOGY,
            'orthopedics': SpecialtyEnum.ORTHOPEDICS,
            'orthopedic': SpecialtyEnum.ORTHOPEDICS,
            'bone': SpecialtyEnum.ORTHOPEDICS,
            'pediatrics': SpecialtyEnum.PEDIATRICS,
            'pediatric': SpecialtyEnum.PEDIATRICS,
            'child': SpecialtyEnum.PEDIATRICS,
            'gynecology': SpecialtyEnum.GYNECOLOGY,
            'gynecologist': SpecialtyEnum.GYNECOLOGY,
            'lady doctor': SpecialtyEnum.GYNECOLOGY,
            'dermatology': SpecialtyEnum.DERMATOLOGY,
            'dermatologist': SpecialtyEnum.DERMATOLOGY,
            'skin': SpecialtyEnum.DERMATOLOGY,
            'neurology': SpecialtyEnum.NEUROLOGY,
            'neurologist': SpecialtyEnum.NEUROLOGY,
            'brain': SpecialtyEnum.NEUROLOGY,
            'general medicine': SpecialtyEnum.GENERAL_MEDICINE,
            'general': SpecialtyEnum.GENERAL_MEDICINE,
            'physician': SpecialtyEnum.GENERAL_MEDICINE,
            'psychiatry': SpecialtyEnum.PSYCHIATRY,
            'psychiatrist': SpecialtyEnum.PSYCHIATRY,
            'oncology': SpecialtyEnum.ONCOLOGY,
            'oncologist': SpecialtyEnum.ONCOLOGY,
            'emergency': SpecialtyEnum.EMERGENCY
        }
        
        specialty_enum = specialty_mapping.get(specialty.lower())
        if specialty_enum:
            return self.db.query(Doctor).filter(
                and_(Doctor.specialty == specialty_enum, Doctor.is_active == True)
            ).all()
        return []
    
    def get_appointments_by_doctor_name(self, doctor_name: str) -> List[Appointment]:
        """Get appointments by doctor name"""
        return self.db.query(Appointment).join(Doctor).filter(
            or_(
                Doctor.first_name.ilike(f"%{doctor_name}%"),
                Doctor.last_name.ilike(f"%{doctor_name}%")
            )
        ).order_by(Appointment.appointment_date.desc()).all()
    
    def get_appointments_by_date(self, date_str: str) -> List[Appointment]:
        """Get appointments by date string"""
        try:
            # Parse date string (you might need to handle different formats)
            if date_str.lower() == 'today':
                target_date = datetime.now().date()
            elif date_str.lower() == 'tomorrow':
                target_date = (datetime.now() + timedelta(days=1)).date()
            else:
                # Try to parse date string
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            
            start_datetime = datetime.combine(target_date, datetime.min.time())
            end_datetime = datetime.combine(target_date, datetime.max.time())
            
            return self.db.query(Appointment).filter(
                and_(
                    Appointment.appointment_date >= start_datetime,
                    Appointment.appointment_date <= end_datetime
                )
            ).order_by(Appointment.appointment_date).all()
        except:
            return []
    
    def get_recent_appointments(self, limit: int = 10) -> List[Appointment]:
        """Get recent appointments"""
        return self.db.query(Appointment).order_by(
            Appointment.created_at.desc()
        ).limit(limit).all()