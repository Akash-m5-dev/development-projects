from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.sql import func
from .base import Base
import enum

class MessageTypeEnum(enum.Enum):
    INCOMING = "incoming"
    OUTGOING = "outgoing"

class MessageLog(Base):
    __tablename__ = "message_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), nullable=False, index=True)
    message_text = Column(Text, nullable=False)
    message_type = Column(Enum(MessageTypeEnum), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<MessageLog(phone={self.phone_number}, type={self.message_type.value})>"