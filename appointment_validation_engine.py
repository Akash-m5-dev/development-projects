"""
Hospital Appointment Booking - Business Rules Validation Engine
Implements comprehensive validation logic for appointment booking system
"""

from datetime import datetime, timedelta, time
from enum import Enum
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Priority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4

class UrgencyLevel(Enum):
    ROUTINE = "ROUTINE"
    URGENT = "URGENT"
    EMERGENCY = "EMERGENCY"
    CRITICAL = "CRITICAL"

class AppointmentStatus(Enum):
    SCHEDULED = "SCHEDULED"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"

@dataclass
class ValidationResult:
    """Result of rule validation"""
    is_valid: bool
    violations: List[str]
    warnings: List[str]
    suggestions: List[str]
    override_required: bool = False
    emergency_escalation: bool = False

@dataclass
class Doctor:
    """Doctor entity with scheduling information"""
    id: int
    name: str
    specializations: List[str]
    department_id: int
    is_active: bool
    max_appointments_per_day: int
    consultation_duration: int  # minutes
    working_days: List[int]  # 0=Monday, 6=Sunday
    start_time: time
    end_time: time
    break_start: Optional[time]
    break_end: Optional[time]
    emergency_on_call: bool
    current_appointments_today: int = 0

@dataclass
class Patient:
    """Patient entity with booking history"""
    id: int
    phone: str
    name: str
    age: int
    appointments_this_month: int
    no_show_rate: float  # percentage
    cancellation_rate: float  # percentage
    preferred_doctor_id: Optional[int]
    medical_history: List[str]

@dataclass
class AppointmentRequest:
    """Appointment booking request"""
    patient: Patient
    doctor_id: int
    appointment_date: datetime
    appointment_time: time
    symptoms: str
    urgency_level: UrgencyLevel
    appointment_type: str
    duration_minutes: int = 30

class BusinessRuleEngine:
    """Main business rule engine for appointment validation"""
    
    def __init__(self):
        self.emergency_slot_percentage = 0.20  # 20% slots reserved for emergency
        self.max_advance_booking_days = 30
        self.min_advance_booking_hours = 2
        self.appointment_buffer_minutes = 15
        self.max_concurrent_bookings_per_patient = 1
        self.max_monthly_appointments_per_patient = 10
        
    def validate_appointment(self, request: AppointmentRequest, doctor: Doctor, 
                           existing_appointments: List[Dict]) -> ValidationResult:
        """
        Main validation method that runs all business rules
        """
        result = ValidationResult(
            is_valid=True,
            violations=[],
            warnings=[],
            suggestions=[]
        )
        
        # Execute rules in priority order
        self._validate_critical_rules(request, doctor, existing_appointments, result)
        
        if result.is_valid:  # Only continue if critical rules pass
            self._validate_high_priority_rules(request, doctor, existing_appointments, result)
            self._validate_medium_priority_rules(request, doctor, existing_appointments, result)
            self._validate_low_priority_rules(request, doctor, existing_appointments, result)
        
        # Final validation decision
        result.is_valid = len(result.violations) == 0
        
        logger.info(f"Validation result for appointment request: {result.is_valid}")
        return result
    
    def _validate_critical_rules(self, request: AppointmentRequest, doctor: Doctor,
                                existing_appointments: List[Dict], result: ValidationResult):
        """Critical rules that must pass for any appointment"""
        
        # Rule ES-001: Emergency Priority Override
        if request.urgency_level in [UrgencyLevel.EMERGENCY, UrgencyLevel.CRITICAL]:
            result.emergency_escalation = True
            logger.info("Emergency appointment detected - applying priority rules")
            return  # Emergency appointments bypass most restrictions
        
        # Rule DA-001: Basic Doctor Availability
        if not doctor.is_active:
            result.violations.append(f"Doctor {doctor.name} is not currently active")
            return
        
        # Rule SC-001: Time Slot Uniqueness
        appointment_datetime = datetime.combine(request.appointment_date.date(), request.appointment_time)
        if self._has_slot_conflict(appointment_datetime, doctor.id, existing_appointments, request.duration_minutes):
            result.violations.append("Time slot is already booked or conflicts with existing appointment")
            return
        
        # Rule SYS-002: Data Consistency
        if not self._validate_data_consistency(request, doctor):
            result.violations.append("Data consistency validation failed")
            return
    
    def _validate_high_priority_rules(self, request: AppointmentRequest, doctor: Doctor,
                                    existing_appointments: List[Dict], result: ValidationResult):
        """High priority rules for normal operations"""
        
        # Rule DA-002: Doctor Schedule Validation
        if not self._is_within_working_hours(request, doctor):
            result.violations.append(f"Appointment time is outside doctor's working hours")
        
        # Rule DA-004: Doctor Capacity Limits
        if doctor.current_appointments_today >= doctor.max_appointments_per_day:
            if request.urgency_level == UrgencyLevel.URGENT:
                result.override_required = True
                result.warnings.append("Doctor at capacity - supervisor approval required for urgent case")
            else:
                result.violations.append(f"Doctor has reached daily appointment limit ({doctor.max_appointments_per_day})")
        
        # Rule WH-001: Hospital Operating Hours
        if not self._is_within_hospital_hours(request.appointment_date, request.appointment_time):
            result.violations.append("Appointment time is outside hospital operating hours")
        
        # Rule SC-002: Appointment Buffer Time
        if not self._has_adequate_buffer_time(request, existing_appointments):
            result.violations.append(f"Insufficient buffer time between appointments (minimum {self.appointment_buffer_minutes} minutes required)")
    
    def _validate_medium_priority_rules(self, request: AppointmentRequest, doctor: Doctor,
                                      existing_appointments: List[Dict], result: ValidationResult):
        """Medium priority rules that generate warnings"""
        
        # Rule PB-002: Appointment Frequency Limits
        if request.patient.appointments_this_month >= self.max_monthly_appointments_per_patient:
            result.warnings.append(f"Patient has {request.patient.appointments_this_month} appointments this month (limit: {self.max_monthly_appointments_per_patient})")
        
        # Rule PB-003: Advance Booking Limits
        days_in_advance = (request.appointment_date.date() - datetime.now().date()).days
        if days_in_advance > self.max_advance_booking_days:
            result.violations.append(f"Cannot book more than {self.max_advance_booking_days} days in advance")
        
        hours_in_advance = (datetime.combine(request.appointment_date.date(), request.appointment_time) - datetime.now()).total_seconds() / 3600
        if hours_in_advance < self.min_advance_booking_hours:
            if request.urgency_level in [UrgencyLevel.URGENT, UrgencyLevel.EMERGENCY]:
                result.warnings.append("Same-day urgent appointment - confirming availability")
            else:
                result.violations.append(f"Must book at least {self.min_advance_booking_hours} hours in advance")
        
        # Rule DA-003: Doctor Specialization Match
        if not self._is_specialization_match(request, doctor):
            result.warnings.append("Doctor specialization may not be optimal for reported symptoms")
        
        # Rule SC-003: Concurrent Appointment Limits
        if self._has_concurrent_appointments(request, existing_appointments):
            result.violations.append("Patient already has an appointment at this time")
    
    def _validate_low_priority_rules(self, request: AppointmentRequest, doctor: Doctor,
                                   existing_appointments: List[Dict], result: ValidationResult):
        """Low priority rules that generate suggestions"""
        
        # Rule PB-004: Patient History Consideration
        if request.patient.preferred_doctor_id and request.patient.preferred_doctor_id != doctor.id:
            result.suggestions.append(f"Patient's preferred doctor is available at alternative times")
        
        # Patient reliability check
        if request.patient.no_show_rate > 30:
            result.warnings.append(f"Patient has high no-show rate ({request.patient.no_show_rate:.1f}%) - consider confirmation call")
        
        if request.patient.cancellation_rate > 50:
            result.warnings.append(f"Patient has high cancellation rate ({request.patient.cancellation_rate:.1f}%) - consider overbooking protection")
    
    def _has_slot_conflict(self, appointment_datetime: datetime, doctor_id: int,
                          existing_appointments: List[Dict], duration_minutes: int) -> bool:
        """Check if the requested slot conflicts with existing appointments"""
        
        appointment_end = appointment_datetime + timedelta(minutes=duration_minutes)
        
        for existing in existing_appointments:
            if existing['doctor_id'] != doctor_id:
                continue
                
            existing_start = existing['appointment_datetime']
            existing_end = existing_start + timedelta(minutes=existing['duration_minutes'])
            
            # Check for overlap
            if (appointment_datetime < existing_end and appointment_end > existing_start):
                return True
        
        return False
    
    def _is_within_working_hours(self, request: AppointmentRequest, doctor: Doctor) -> bool:
        """Validate appointment is within doctor's working hours"""
        
        # Check working day
        weekday = request.appointment_date.weekday()  # 0=Monday, 6=Sunday
        if weekday not in doctor.working_days:
            return False
        
        # Check working hours
        if request.appointment_time < doctor.start_time or request.appointment_time > doctor.end_time:
            return False
        
        # Check break time
        if doctor.break_start and doctor.break_end:
            if doctor.break_start <= request.appointment_time <= doctor.break_end:
                return False
        
        return True
    
    def _is_within_hospital_hours(self, appointment_date: datetime, appointment_time: time) -> bool:
        """Validate appointment is within hospital operating hours"""
        
        # Standard hospital hours (can be made configurable)
        hospital_open = time(8, 0)  # 8:00 AM
        hospital_close = time(20, 0)  # 8:00 PM
        
        # Weekend hours (reduced)
        weekend_open = time(9, 0)  # 9:00 AM
        weekend_close = time(17, 0)  # 5:00 PM
        
        weekday = appointment_date.weekday()
        
        if weekday >= 5:  # Weekend
            return weekend_open <= appointment_time <= weekend_close
        else:  # Weekday
            return hospital_open <= appointment_time <= hospital_close
    
    def _has_adequate_buffer_time(self, request: AppointmentRequest,
                                 existing_appointments: List[Dict]) -> bool:
        """Check if there's adequate buffer time between appointments"""
        
        appointment_datetime = datetime.combine(request.appointment_date.date(), request.appointment_time)
        buffer_delta = timedelta(minutes=self.appointment_buffer_minutes)
        
        for existing in existing_appointments:
            existing_start = existing['appointment_datetime']
            existing_end = existing_start + timedelta(minutes=existing['duration_minutes'])
            
            # Check buffer before new appointment
            if existing_end + buffer_delta > appointment_datetime and existing_end <= appointment_datetime:
                return False
            
            # Check buffer after new appointment
            new_end = appointment_datetime + timedelta(minutes=request.duration_minutes)
            if new_end + buffer_delta > existing_start and new_end <= existing_start:
                return False
        
        return True
    
    def _is_specialization_match(self, request: AppointmentRequest, doctor: Doctor) -> bool:
        """Check if doctor's specialization matches patient's symptoms"""
        
        # Simple keyword matching (can be enhanced with ML)
        symptoms_lower = request.symptoms.lower()
        
        specialization_keywords = {
            'cardiology': ['chest pain', 'heart', 'cardiac', 'palpitation', 'blood pressure'],
            'orthopedic': ['bone', 'joint', 'fracture', 'back pain', 'knee pain', 'arthritis'],
            'dermatology': ['skin', 'rash', 'acne', 'allergy', 'itching'],
            'neurology': ['headache', 'migraine', 'seizure', 'memory', 'dizziness'],
            'gastroenterology': ['stomach', 'digestive', 'nausea', 'vomiting', 'diarrhea'],
            'pediatrics': ['child', 'baby', 'infant', 'vaccination'],
            'gynecology': ['pregnancy', 'menstrual', 'women health'],
            'ophthalmology': ['eye', 'vision', 'sight', 'blind'],
            'ent': ['ear', 'nose', 'throat', 'hearing', 'sinus']
        }
        
        for specialization in doctor.specializations:
            spec_lower = specialization.lower()
            if spec_lower in specialization_keywords:
                keywords = specialization_keywords[spec_lower]
                if any(keyword in symptoms_lower for keyword in keywords):
                    return True
        
        # General physician can handle basic cases
        if 'general' in [s.lower() for s in doctor.specializations]:
            return True
        
        return False
    
    def _has_concurrent_appointments(self, request: AppointmentRequest,
                                   existing_appointments: List[Dict]) -> bool:
        """Check if patient has concurrent appointments"""
        
        appointment_datetime = datetime.combine(request.appointment_date.date(), request.appointment_time)
        
        for existing in existing_appointments:
            if existing['patient_id'] == request.patient.id:
                existing_start = existing['appointment_datetime']
                existing_end = existing_start + timedelta(minutes=existing['duration_minutes'])
                new_end = appointment_datetime + timedelta(minutes=request.duration_minutes)
                
                # Check for overlap
                if (appointment_datetime < existing_end and new_end > existing_start):
                    return True
        
        return False
    
    def _validate_data_consistency(self, request: AppointmentRequest, doctor: Doctor) -> bool:
        """Validate data consistency and integrity"""
        
        # Basic data validation
        if not request.patient.phone or len(request.patient.phone) < 10:
            return False
        
        if not request.patient.name or len(request.patient.name.strip()) < 2:
            return False
        
        if request.patient.age < 0 or request.patient.age > 150:
            return False
        
        if request.duration_minutes <= 0 or request.duration_minutes > 240:  # Max 4 hours
            return False
        
        return True

class EmergencySlotManager:
    """Manages emergency slot allocation and escalation"""
    
    def __init__(self, total_daily_slots: int):
        self.total_daily_slots = total_daily_slots
        self.emergency_slots = int(total_daily_slots * 0.20)  # 20% for emergency
        self.used_emergency_slots = 0
    
    def can_allocate_emergency_slot(self) -> bool:
        """Check if emergency slot is available"""
        return self.used_emergency_slots < self.emergency_slots
    
    def allocate_emergency_slot(self) -> bool:
        """Allocate an emergency slot"""
        if self.can_allocate_emergency_slot():
            self.used_emergency_slots += 1
            logger.info(f"Emergency slot allocated. Used: {self.used_emergency_slots}/{self.emergency_slots}")
            return True
        return False
    
    def escalate_emergency(self, request: AppointmentRequest) -> Dict:
        """Escalate emergency when no slots available"""
        escalation_info = {
            'escalation_required': True,
            'escalation_level': 'SUPERVISOR',
            'reason': 'No emergency slots available',
            'patient_condition': request.urgency_level.value,
            'recommended_action': 'Interrupt non-critical appointment or call backup doctor'
        }
        
        logger.warning(f"Emergency escalation required: {escalation_info}")
        return escalation_info

# Example usage and testing
if __name__ == "__main__":
    # Sample data for testing
    doctor = Doctor(
        id=1,
        name="Dr. Patel",
        specializations=["cardiology"],
        department_id=1,
        is_active=True,
        max_appointments_per_day=20,
        consultation_duration=30,
        working_days=[0, 1, 2, 3, 4],  # Monday to Friday
        start_time=time(9, 0),
        end_time=time(17, 0),
        break_start=time(13, 0),
        break_end=time(14, 0),
        emergency_on_call=True,
        current_appointments_today=5
    )
    
    patient = Patient(
        id=1,
        phone="9876543210",
        name="Rajesh Kumar",
        age=45,
        appointments_this_month=2,
        no_show_rate=10.0,
        cancellation_rate=20.0,
        preferred_doctor_id=1,
        medical_history=["hypertension"]
    )
    
    request = AppointmentRequest(
        patient=patient,
        doctor_id=1,
        appointment_date=datetime.now() + timedelta(days=1),
        appointment_time=time(10, 30),
        symptoms="chest pain since 2 days",
        urgency_level=UrgencyLevel.ROUTINE,
        appointment_type="consultation",
        duration_minutes=30
    )
    
    # Test the rule engine
    rule_engine = BusinessRuleEngine()
    existing_appointments = []  # Empty for this test
    
    result = rule_engine.validate_appointment(request, doctor, existing_appointments)
    
    print(f"Validation Result: {result.is_valid}")
    print(f"Violations: {result.violations}")
    print(f"Warnings: {result.warnings}")
    print(f"Suggestions: {result.suggestions}")