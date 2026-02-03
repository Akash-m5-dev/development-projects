from sqlalchemy import Column, String, Text, Boolean, Time
from sqlalchemy.orm import relationship
from .base import BaseModel

class Clinic(BaseModel):
    __tablename__ = "clinics"
    
    name = Column(String(200), nullable=False, index=True)
    address = Column(Text, nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(100), nullable=True)
    website = Column(String(200), nullable=True)
    
    opening_time = Column(Time, nullable=False)
    closing_time = Column(Time, nullable=False)
    
    is_active = Column(Boolean, default=True)
    emergency_available = Column(Boolean, default=False)
    
    description = Column(Text, nullable=True)
    
    doctors = relationship("Doctor", back_populates="clinic", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="clinic")
    
    def __repr__(self):
        return f"<Clinic(id={self.id}, name='{self.name}')>"