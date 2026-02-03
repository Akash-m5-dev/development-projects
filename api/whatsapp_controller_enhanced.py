from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
import asyncio
from datetime import datetime
from services.database_service import DatabaseService
from models import Patient, Appointment, Doctor, Clinic
from models.appointment import AppointmentStatusEnum, AppointmentTypeEnum

router = APIRouter()

class WhatsAppMessage(BaseModel):
    phone: str
    message: str
    timestamp: Optional[datetime] = None
    message_type: str = "text"

class WhatsAppResponse(BaseModel):
    phone: str
    message: str
    success: bool = True

class WebhookPayload(BaseModel):
    entry: list
    object: str

class MessageLog(BaseModel):
    id: Optional[int] = None
    phone: str
    message: str
    direction: str  # "incoming" or "outgoing"
    timestamp: datetime
    processed: bool = False
    response_sent: bool = False

# In-memory storage for message logs (in production, use database)
message_logs: List[MessageLog] = []
message_queue = asyncio.Queue()

@router.post("/webhook")
async def whatsapp_webhook(payload: Dict[Any, Any]):
    """Receive messages from WhatsApp Business API"""
    try:
        if "entry" in payload:
            for entry in payload["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            value = change.get("value", {})
                            messages = value.get("messages", [])
                            
                            for message in messages:
                                phone = message.get("from", "")
                                text = ""
                                
                                if message.get("type") == "text":
                                    text = message.get("text", {}).get("body", "")
                                
                                whatsapp_msg = WhatsAppMessage(
                                    phone=phone,
                                    message=text,
                                    timestamp=datetime.now(),
                                    message_type=message.get("type", "text")
                                )
                                
                                # Log incoming message
                                await log_message(whatsapp_msg, "incoming")
                                
                                # Add to processing queue
                                await message_queue.put(whatsapp_msg)
        
        return {"status": "received"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/webhook")
async def verify_webhook(hub_mode: str, hub_verify_token: str, hub_challenge: str):
    """Verify webhook for WhatsApp Business API"""
    verify_token = "hospital_bot_token_123"
    
    if hub_mode == "subscribe" and hub_verify_token == verify_token:
        return int(hub_challenge)
    else:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.post("/send")
async def send_message(response: WhatsAppResponse):
    """Send message to WhatsApp"""
    try:
        print(f"Sending message to {response.phone}: {response.message}")
        
        # Log outgoing message
        outgoing_msg = WhatsAppMessage(
            phone=response.phone,
            message=response.message,
            timestamp=datetime.now(),
            message_type="text"
        )
        await log_message(outgoing_msg, "outgoing")
        
        return {"status": "sent", "phone": response.phone}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/messages")
async def get_pending_messages():
    """Get pending messages from queue"""
    messages = []
    try:
        while not message_queue.empty():
            msg = await asyncio.wait_for(message_queue.get(), timeout=0.1)
            messages.append(msg)
    except asyncio.TimeoutError:
        pass
    
    return {"messages": messages, "count": len(messages)}

@router.get("/message-logs")
async def get_message_logs(limit: int = 50):
    """Get message logs"""
    recent_logs = message_logs[-limit:] if len(message_logs) > limit else message_logs
    return {"logs": recent_logs, "total": len(message_logs)}

@router.post("/process")
async def process_message(message: WhatsAppMessage, background_tasks: BackgroundTasks):
    """Process incoming message"""
    try:
        # Log incoming message
        await log_message(message, "incoming")
        
        # Process in background
        background_tasks.add_task(handle_message_processing, message)
        return {"status": "processing", "phone": message.phone}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/book-appointment")
async def book_appointment(
    phone: str,
    doctor_name: str,
    appointment_date: str,
    reason: Optional[str] = None
):
    """Book an appointment via API"""
    try:
        db_service = DatabaseService()
        
        # Find or create patient
        patient = db_service.get_patient_by_phone(phone)
        if not patient:
            return {"status": "error", "message": "Patient not found. Please register first."}
        
        # Find doctor
        doctors = db_service.db.query(Doctor).filter(
            Doctor.first_name.contains(doctor_name.split()[0]) |
            Doctor.last_name.contains(doctor_name.split()[-1])
        ).all()
        
        if not doctors:
            return {"status": "error", "message": f"Doctor {doctor_name} not found."}
        
        doctor = doctors[0]
        clinic = doctor.clinic
        
        # Parse appointment date
        try:
            appointment_datetime = datetime.fromisoformat(appointment_date.replace('Z', '+00:00'))
        except:
            return {"status": "error", "message": "Invalid date format. Use ISO format."}
        
        # Create appointment
        appointment_data = {
            "appointment_date": appointment_datetime,
            "duration_minutes": 30,
            "status": AppointmentStatusEnum.SCHEDULED,
            "appointment_type": AppointmentTypeEnum.CONSULTATION,
            "reason": reason or "Appointment booked via WhatsApp",
            "fee_amount": doctor.consultation_fee,
            "reminder_sent": False,
            "patient_id": patient.id,
            "doctor_id": doctor.id,
            "clinic_id": clinic.id
        }
        
        appointment = db_service.create_appointment(appointment_data)
        
        db_service.close()
        
        return {
            "status": "success",
            "message": "Appointment booked successfully",
            "appointment_id": appointment.id,
            "appointment_date": appointment.appointment_date.isoformat(),
            "doctor": doctor.full_name,
            "clinic": clinic.name
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

@router.get("/patient-appointments/{phone}")
async def get_patient_appointments(phone: str):
    """Get appointments for a patient by phone number"""
    try:
        db_service = DatabaseService()
        
        patient = db_service.get_patient_by_phone(phone)
        if not patient:
            return {"status": "error", "message": "Patient not found"}
        
        appointments = db_service.get_patient_appointments(patient.id, upcoming_only=True)
        
        appointment_list = []
        for appointment in appointments:
            appointment_list.append({
                "id": appointment.id,
                "date": appointment.appointment_date.isoformat(),
                "doctor": appointment.doctor.full_name,
                "clinic": appointment.clinic.name,
                "status": appointment.status.value,
                "reason": appointment.reason
            })
        
        db_service.close()
        
        return {
            "status": "success",
            "patient": patient.full_name,
            "appointments": appointment_list,
            "count": len(appointment_list)
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

async def log_message(message: WhatsAppMessage, direction: str):
    """Log message to memory (in production, save to database)"""
    log_entry = MessageLog(
        id=len(message_logs) + 1,
        phone=message.phone,
        message=message.message,
        direction=direction,
        timestamp=message.timestamp or datetime.now(),
        processed=False,
        response_sent=False
    )
    message_logs.append(log_entry)
    print(f"📝 Logged {direction} message from {message.phone}: {message.message[:50]}...")

async def handle_message_processing(message: WhatsAppMessage):
    """Process incoming message and generate response"""
    print(f"Processing message from {message.phone}: {message.message}")
    
    try:
        db_service = DatabaseService()
        
        # Find patient by phone
        patient = db_service.get_patient_by_phone(message.phone)
        patient_name = patient.full_name if patient else "there"
        
        message_lower = message.message.lower()
        response_text = f"Hello {patient_name}! Thank you for contacting our hospital."
        
        if any(word in message_lower for word in ["appointment", "book", "schedule"]):
            if patient:
                upcoming = db_service.get_patient_appointments(patient.id, upcoming_only=True)
                response_text = f"I can help you book an appointment. You currently have {len(upcoming)} upcoming appointments. Please provide:\n1. Doctor name\n2. Preferred date and time\n3. Reason for visit"
            else:
                response_text = "I can help you book an appointment. Please provide your full name first, then:\n1. Doctor name\n2. Preferred date and time\n3. Reason for visit"
        
        elif any(word in message_lower for word in ["cancel", "reschedule"]):
            if patient:
                upcoming = db_service.get_patient_appointments(patient.id, upcoming_only=True)
                if upcoming:
                    response_text = f"I can help you with appointment changes. You have {len(upcoming)} upcoming appointments:\n"
                    for apt in upcoming[:3]:  # Show first 3
                        response_text += f"• {apt.appointment_date.strftime('%Y-%m-%d %H:%M')} with {apt.doctor.full_name}\n"
                    response_text += "Please specify which appointment you'd like to change."
                else:
                    response_text = "You don't have any upcoming appointments to cancel or reschedule."
            else:
                response_text = "Please provide your phone number to check your appointments."
        
        elif any(word in message_lower for word in ["doctor", "doctors", "specialist"]):
            doctors = db_service.get_available_doctors()
            response_text = "Our available doctors:\n"
            for doctor in doctors[:5]:  # Show first 5
                response_text += f"• {doctor.full_name} - {doctor.specialty.value} (${doctor.consultation_fee})\n"
        
        elif any(word in message_lower for word in ["emergency", "urgent", "help"]):
            response_text = "🚨 For medical emergencies, please call 911 immediately or visit our emergency department.\n\nOur hospital address:\nCity General Hospital\n123 Main Street, Downtown\n\nEmergency: 24/7\nPhone: +1-555-0123"
        
        elif any(word in message_lower for word in ["hours", "time", "open"]):
            response_text = "🏥 Hospital Hours:\n• Emergency: 24/7\n• General Clinic: Mon-Fri 8AM-6PM\n• Specialist Clinic: Mon-Fri 9AM-5PM\n• Saturday: 9AM-2PM\n• Sunday: Emergency only"
        
        else:
            response_text += " How can I assist you today?\n\nI can help with:\n• Booking appointments\n• Canceling/rescheduling\n• Doctor information\n• Hospital hours\n• Emergency assistance"
        
        db_service.close()
        
        # Send response
        response = WhatsAppResponse(
            phone=message.phone,
            message=response_text
        )
        
        # Log outgoing response
        await log_message(WhatsAppMessage(
            phone=response.phone,
            message=response.message,
            timestamp=datetime.now()
        ), "outgoing")
        
        await asyncio.sleep(1)
        print(f"Auto-response sent to {response.phone}: {response.message[:100]}...")
        
    except Exception as e:
        print(f"Error processing message: {e}")
        
        # Send error response
        error_response = WhatsAppResponse(
            phone=message.phone,
            message="I'm sorry, I encountered an error processing your message. Please try again or call us at +1-555-0123."
        )
        
        await log_message(WhatsAppMessage(
            phone=error_response.phone,
            message=error_response.message,
            timestamp=datetime.now()
        ), "outgoing")