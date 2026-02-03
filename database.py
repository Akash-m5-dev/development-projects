from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from models.base import Base
from models import Clinic, Doctor, Patient, Appointment, MessageLog
import os
from typing import Generator, List, Optional
from datetime import datetime, timedelta

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hospital.db")

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=True
    )
else:
    engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session() -> Session:
    return SessionLocal()

class DatabaseManager:
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def create_all_tables(self):
        Base.metadata.create_all(bind=self.engine)
    
    def drop_all_tables(self):
        Base.metadata.drop_all(bind=self.engine)
    
    def get_session(self) -> Session:
        return self.SessionLocal()
    
    def close_session(self, session: Session):
        session.close()

db_manager = DatabaseManager()

def get_recent_messages(phone_number: Optional[str] = None, limit: int = 50) -> List[MessageLog]:
    """Get recent messages from the database"""
    with get_db_session() as db:
        query = db.query(MessageLog)
        if phone_number:
            query = query.filter(MessageLog.phone_number == phone_number)
        return query.order_by(desc(MessageLog.created_at)).limit(limit).all()

def get_appointment_requests_from_messages(hours_back: int = 24) -> List[dict]:
    """Get potential appointment requests from recent messages"""
    cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
    
    with get_db_session() as db:
        messages = db.query(MessageLog).filter(
            MessageLog.created_at >= cutoff_time,
            MessageLog.message_type == 'incoming'
        ).order_by(desc(MessageLog.created_at)).all()
        
        appointment_requests = []
        for msg in messages:
            # Check if message contains appointment-like data
            text = msg.message_text.lower()
            if any(keyword in text for keyword in ['today', 'tomorrow', 'appointment', 'book', 'schedule']):
                appointment_requests.append({
                    'id': msg.id,
                    'phone_number': msg.phone_number,
                    'message': msg.message_text,
                    'timestamp': msg.created_at,
                    'parsed_data': parse_appointment_message(msg.message_text)
                })
        
        return appointment_requests

def parse_appointment_message(message: str) -> dict:
    """Parse appointment details from message text"""
    parts = [part.strip() for part in message.split(',')]
    
    parsed = {
        'name': None,
        'date': None,
        'time': None,
        'department': None
    }
    
    if len(parts) >= 4:
        parsed['name'] = parts[0]
        parsed['date'] = parts[1]
        parsed['time'] = parts[2]
        parsed['department'] = parts[3]
    
    return parsed

def get_patient_by_phone(phone_number: str) -> Optional[Patient]:
    """Get patient by phone number"""
    with get_db_session() as db:
        return db.query(Patient).filter(
            (Patient.phone == phone_number) | 
            (Patient.whatsapp_number == phone_number)
        ).first()

def get_appointments_by_patient_phone(phone_number: str) -> List[Appointment]:
    """Get appointments for a patient by phone number"""
    with get_db_session() as db:
        patient = get_patient_by_phone(phone_number)
        if patient:
            return db.query(Appointment).filter(
                Appointment.patient_id == patient.id
            ).order_by(desc(Appointment.appointment_date)).all()
        return []