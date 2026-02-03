from sqlalchemy import Column, String, DateTime, Text, Boolean, Integer, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum
from datetime import datetime

class AppointmentStatusEnum(enum.Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"

class AppointmentTypeEnum(enum.Enum):
    CONSULTATION = "consultation"
    FOLLOW_UP = "follow_up"
    EMERGENCY = "emergency"
    ROUTINE_CHECKUP = "routine_checkup"
    VACCINATION = "vaccination"
    DIAGNOSTIC = "diagnostic"

class Appointment(BaseModel):
    __tablename__ = "appointments"
    
    appointment_date = Column(DateTime, nullable=False, index=True)
    duration_minutes = Column(Integer, default=30)
    
    status = Column(Enum(AppointmentStatusEnum), default=AppointmentStatusEnum.SCHEDULED, index=True)
    appointment_type = Column(Enum(AppointmentTypeEnum), default=AppointmentTypeEnum.CONSULTATION)
    
    reason = Column(Text, nullable=True)
    symptoms = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    
    prescription = Column(Text, nullable=True)
    diagnosis = Column(Text, nullable=True)
    
    fee_amount = Column(Integer, nullable=False, default=0)
    is_paid = Column(Boolean, default=False)
    
    reminder_sent = Column(Boolean, default=False)
    
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    clinic_id = Column(Integer, ForeignKey("clinics.id"), nullable=False)
    
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    clinic = relationship("Clinic", back_populates="appointments")
    
    @property
    def is_upcoming(self):
        return self.appointment_date > datetime.utcnow() and self.status in [
            AppointmentStatusEnum.SCHEDULED, 
            AppointmentStatusEnum.CONFIRMED
        ]
    
    @property
    def is_past(self):
        return self.appointment_date < datetime.utcnow()
    
    def __repr__(self):
        return f"<Appointment(id={self.id}, patient='{self.patient.full_name if self.patient else 'N/A'}', doctor='{self.doctor.full_name if self.doctor else 'N/A'}', date='{self.appointment_date}', status='{self.status.value}')>"