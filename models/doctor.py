from sqlalchemy import Column, String, Text, Boolean, Integer, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .base import BaseModel
import enum

class SpecialtyEnum(enum.Enum):
    GENERAL_MEDICINE = "general_medicine"
    CARDIOLOGY = "cardiology"
    DERMATOLOGY = "dermatology"
    ORTHOPEDICS = "orthopedics"
    PEDIATRICS = "pediatrics"
    GYNECOLOGY = "gynecology"
    NEUROLOGY = "neurology"
    PSYCHIATRY = "psychiatry"
    ONCOLOGY = "oncology"
    EMERGENCY = "emergency"

class Doctor(BaseModel):
    __tablename__ = "doctors"
    
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=False)
    
    license_number = Column(String(50), unique=True, nullable=False)
    specialty = Column(Enum(SpecialtyEnum), nullable=False)
    
    years_experience = Column(Integer, nullable=False, default=0)
    qualification = Column(Text, nullable=True)
    bio = Column(Text, nullable=True)
    
    consultation_fee = Column(Integer, nullable=False, default=0)
    
    is_active = Column(Boolean, default=True)
    is_available = Column(Boolean, default=True)
    
    clinic_id = Column(Integer, ForeignKey("clinics.id"), nullable=False)
    
    clinic = relationship("Clinic", back_populates="doctors")
    appointments = relationship("Appointment", back_populates="doctor")
    
    @property
    def full_name(self):
        return f"Dr. {self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<Doctor(id={self.id}, name='{self.full_name}', specialty='{self.specialty.value}')>"