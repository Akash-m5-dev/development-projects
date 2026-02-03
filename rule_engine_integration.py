"""
Integration layer between Rasa actions and Business Rules Engine
Provides seamless integration for appointment booking validation
"""

import yaml
import json
from datetime import datetime, time, timedelta
from typing import Dict, List, Optional, Any
from appointment_validation_engine import (
    BusinessRuleEngine, 
    ValidationResult, 
    Doctor, 
    Patient, 
    AppointmentRequest,
    UrgencyLevel,
    EmergencySlotManager
)
import logging

logger = logging.getLogger(__name__)

class RuleEngineIntegration:
    """Integration layer for Rasa actions with business rules"""
    
    def __init__(self, config_path: str = "business_rules_config.yaml"):
        self.rule_engine = BusinessRuleEngine()
        self.emergency_manager = EmergencySlotManager(total_daily_slots=100)
        self.config = self._load_config(config_path)
        self._initialize_rule_engine()
    
    def _load_config(self, config_path: str) -> Dict:
        """Load business rules configuration"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            logger.info("Business rules configuration loaded successfully")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Fallback default configuration"""
        return {
            'booking_rules': {
                'advance_booking': {
                    'max_days_in_advance': 30,
                    'min_hours_in_advance': 2
                },
                'patient_limits': {
                    'max_appointments_per_month': 10
                }
            },
            'emergency_slots': {
                'reservation_percentage': 20
            }
        }
    
    def _initialize_rule_engine(self):
        """Initialize rule engine with configuration"""
        booking_config = self.config.get('booking_rules', {})
        advance_config = booking_config.get('advance_booking', {})
        patient_config = booking_config.get('patient_limits', {})
        
        self.rule_engine.max_advance_booking_days = advance_config.get('max_days_in_advance', 30)
        self.rule_engine.min_advance_booking_hours = advance_config.get('min_hours_in_advance', 2)
        self.rule_engine.max_monthly_appointments_per_patient = patient_config.get('max_appointments_per_month', 10)
        
        emergency_config = self.config.get('emergency_slots', {})
        self.rule_engine.emergency_slot_percentage = emergency_config.get('reservation_percentage', 20) / 100
    
    def validate_appointment_booking(self, booking_data: Dict) -> Dict:
        """
        Main validation method called from Rasa actions
        
        Args:
            booking_data: Dictionary containing appointment booking information
            
        Returns:
            Dictionary with validation results and recommendations
        """
        try:
            # Parse booking data
            request = self._parse_booking_request(booking_data)
            doctor = self._get_doctor_info(booking_data.get('doctor_id'))
            existing_appointments = self._get_existing_appointments(
                booking_data.get('doctor_id'), 
                booking_data.get('appointment_date')
            )
            
            # Validate appointment
            result = self.rule_engine.validate_appointment(request, doctor, existing_appointments)
            
            # Handle emergency escalation
            if result.emergency_escalation:
                escalation_info = self._handle_emergency_escalation(request)
                result.suggestions.extend(escalation_info.get('recommendations', []))
            
            # Format response for Rasa
            return self._format_validation_response(result, request, doctor)
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return {
                'is_valid': False,
                'error': str(e),
                'message': 'System error occurred during validation. Please try again or contact support.',
                'escalate_to_human': True
            }
    
    def _parse_booking_request(self, booking_data: Dict) -> AppointmentRequest:
        """Parse booking data into AppointmentRequest object"""
        
        # Parse patient information
        patient = Patient(
            id=booking_data.get('patient_id', 0),
            phone=booking_data.get('phone_number', ''),
            name=booking_data.get('patient_name', ''),
            age=booking_data.get('patient_age', 30),
            appointments_this_month=booking_data.get('appointments_this_month', 0),
            no_show_rate=booking_data.get('no_show_rate', 0.0),
            cancellation_rate=booking_data.get('cancellation_rate', 0.0),
            preferred_doctor_id=booking_data.get('preferred_doctor_id'),
            medical_history=booking_data.get('medical_history', [])
        )
        
        # Parse appointment details
        appointment_date = self._parse_date(booking_data.get('appointment_date'))
        appointment_time = self._parse_time(booking_data.get('appointment_time'))
        urgency_level = self._parse_urgency(booking_data.get('urgency_level', 'ROUTINE'))
        
        return AppointmentRequest(
            patient=patient,
            doctor_id=booking_data.get('doctor_id'),
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            symptoms=booking_data.get('symptoms', ''),
            urgency_level=urgency_level,
            appointment_type=booking_data.get('appointment_type', 'consultation'),
            duration_minutes=booking_data.get('duration_minutes', 30)
        )
    
    def _get_doctor_info(self, doctor_id: int) -> Doctor:
        """Retrieve doctor information (mock implementation)"""
        # In real implementation, this would query the database
        return Doctor(
            id=doctor_id,
            name=f"Dr. Doctor_{doctor_id}",
            specializations=["general_medicine"],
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
    
    def _get_existing_appointments(self, doctor_id: int, appointment_date: str) -> List[Dict]:
        """Retrieve existing appointments for the doctor on the given date"""
        # Mock implementation - in real system, query database
        return []
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string into datetime object"""
        if not date_str:
            return datetime.now() + timedelta(days=1)
        
        # Handle various date formats
        date_formats = [
            "%Y-%m-%d",
            "%d/%m/%Y",
            "%d-%m-%Y",
            "%Y-%m-%d %H:%M:%S"
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # If no format matches, return tomorrow
        logger.warning(f"Could not parse date: {date_str}, using tomorrow")
        return datetime.now() + timedelta(days=1)
    
    def _parse_time(self, time_str: str) -> time:
        """Parse time string into time object"""
        if not time_str:
            return time(10, 0)  # Default 10:00 AM
        
        # Handle various time formats
        time_formats = [
            "%H:%M",
            "%I:%M %p",
            "%H:%M:%S"
        ]
        
        for fmt in time_formats:
            try:
                return datetime.strptime(time_str, fmt).time()
            except ValueError:
                continue
        
        # If no format matches, return default
        logger.warning(f"Could not parse time: {time_str}, using 10:00 AM")
        return time(10, 0)
    
    def _parse_urgency(self, urgency_str: str) -> UrgencyLevel:
        """Parse urgency string into UrgencyLevel enum"""
        urgency_mapping = {
            'routine': UrgencyLevel.ROUTINE,
            'urgent': UrgencyLevel.URGENT,
            'emergency': UrgencyLevel.EMERGENCY,
            'critical': UrgencyLevel.CRITICAL
        }
        
        return urgency_mapping.get(urgency_str.lower(), UrgencyLevel.ROUTINE)
    
    def _handle_emergency_escalation(self, request: AppointmentRequest) -> Dict:
        """Handle emergency appointment escalation"""
        
        if self.emergency_manager.can_allocate_emergency_slot():
            self.emergency_manager.allocate_emergency_slot()
            return {
                'emergency_slot_allocated': True,
                'recommendations': ['Emergency slot allocated successfully']
            }
        else:
            escalation_info = self.emergency_manager.escalate_emergency(request)
            return {
                'emergency_slot_allocated': False,
                'escalation_required': True,
                'escalation_info': escalation_info,
                'recommendations': [
                    'No emergency slots available',
                    'Supervisor approval required',
                    'Consider interrupting non-critical appointment'
                ]
            }
    
    def _format_validation_response(self, result: ValidationResult, 
                                  request: AppointmentRequest, doctor: Doctor) -> Dict:
        """Format validation result for Rasa response"""
        
        response = {
            'is_valid': result.is_valid,
            'violations': result.violations,
            'warnings': result.warnings,
            'suggestions': result.suggestions,
            'override_required': result.override_required,
            'emergency_escalation': result.emergency_escalation
        }
        
        # Add user-friendly messages
        if result.is_valid:
            response['message'] = self._generate_success_message(request, doctor)
            response['next_steps'] = [
                'Proceed with appointment confirmation',
                'Send confirmation SMS to patient',
                'Update doctor\'s schedule'
            ]
        else:
            response['message'] = self._generate_error_message(result.violations)
            response['alternatives'] = self._suggest_alternatives(request, doctor)
        
        # Add booking metadata
        response['booking_metadata'] = {
            'doctor_name': doctor.name,
            'appointment_datetime': f"{request.appointment_date.date()} {request.appointment_time}",
            'estimated_duration': request.duration_minutes,
            'department': doctor.specializations[0] if doctor.specializations else 'General',
            'urgency_level': request.urgency_level.value
        }
        
        return response
    
    def _generate_success_message(self, request: AppointmentRequest, doctor: Doctor) -> str:
        """Generate user-friendly success message"""
        return (
            f"✅ Appointment validation successful!\n\n"
            f"👨‍⚕️ Doctor: {doctor.name}\n"
            f"📅 Date: {request.appointment_date.strftime('%B %d, %Y')}\n"
            f"🕐 Time: {request.appointment_time.strftime('%I:%M %p')}\n"
            f"⏱️ Duration: {request.duration_minutes} minutes\n\n"
            f"Ready to confirm your appointment!"
        )
    
    def _generate_error_message(self, violations: List[str]) -> str:
        """Generate user-friendly error message"""
        if not violations:
            return "Unable to book appointment due to system constraints."
        
        message = "❌ Unable to book appointment:\n\n"
        for i, violation in enumerate(violations, 1):
            message += f"{i}. {violation}\n"
        
        message += "\nPlease try different options or contact our support team."
        return message
    
    def _suggest_alternatives(self, request: AppointmentRequest, doctor: Doctor) -> List[Dict]:
        """Suggest alternative appointment options"""
        alternatives = []
        
        # Suggest different times
        current_time = request.appointment_time
        for offset in [1, 2, -1, -2]:  # Try +/- 1-2 hours
            alt_time = (datetime.combine(datetime.today(), current_time) + 
                       timedelta(hours=offset)).time()
            
            if doctor.start_time <= alt_time <= doctor.end_time:
                alternatives.append({
                    'type': 'time_alternative',
                    'suggestion': f"Try {alt_time.strftime('%I:%M %p')} on the same day",
                    'appointment_time': alt_time.strftime('%H:%M')
                })
        
        # Suggest different dates
        for days_offset in [1, 2, 3]:
            alt_date = request.appointment_date + timedelta(days=days_offset)
            if alt_date.weekday() in doctor.working_days:
                alternatives.append({
                    'type': 'date_alternative',
                    'suggestion': f"Try {alt_date.strftime('%B %d, %Y')}",
                    'appointment_date': alt_date.strftime('%Y-%m-%d')
                })
        
        # Suggest different doctors (if specialization mismatch)
        alternatives.append({
            'type': 'doctor_alternative',
            'suggestion': "Consider seeing a different specialist",
            'action': 'show_alternative_doctors'
        })
        
        return alternatives[:3]  # Limit to top 3 alternatives
    
    def get_doctor_availability(self, doctor_id: int, date_range: int = 7) -> Dict:
        """Get doctor availability for the next N days"""
        doctor = self._get_doctor_info(doctor_id)
        availability = []
        
        start_date = datetime.now().date()
        for i in range(date_range):
            check_date = start_date + timedelta(days=i)
            
            if check_date.weekday() in doctor.working_days:
                # Generate available slots (simplified)
                slots = []
                current_time = doctor.start_time
                
                while current_time < doctor.end_time:
                    # Skip break time
                    if (doctor.break_start and doctor.break_end and 
                        doctor.break_start <= current_time < doctor.break_end):
                        current_time = doctor.break_end
                        continue
                    
                    slots.append({
                        'time': current_time.strftime('%H:%M'),
                        'available': True,  # Simplified - should check existing appointments
                        'duration': doctor.consultation_duration
                    })
                    
                    # Move to next slot
                    current_time = (datetime.combine(datetime.today(), current_time) + 
                                  timedelta(minutes=doctor.consultation_duration + 15)).time()
                
                availability.append({
                    'date': check_date.strftime('%Y-%m-%d'),
                    'day_name': check_date.strftime('%A'),
                    'slots': slots
                })
        
        return {
            'doctor_id': doctor_id,
            'doctor_name': doctor.name,
            'availability': availability
        }
    
    def cancel_appointment(self, appointment_id: str, cancellation_reason: str = None) -> Dict:
        """Cancel an existing appointment with business rule validation"""
        
        # Mock appointment data - in real system, fetch from database
        appointment_data = {
            'id': appointment_id,
            'patient_id': 1,
            'doctor_id': 1,
            'appointment_datetime': datetime.now() + timedelta(days=1),
            'status': 'SCHEDULED'
        }
        
        # Apply cancellation rules
        cancellation_config = self.config.get('booking_rules', {}).get('cancellation_policy', {})
        free_cancellation_hours = cancellation_config.get('free_cancellation_hours', 24)
        
        appointment_datetime = appointment_data['appointment_datetime']
        hours_until_appointment = (appointment_datetime - datetime.now()).total_seconds() / 3600
        
        cancellation_result = {
            'cancelled': True,
            'appointment_id': appointment_id,
            'cancellation_fee': 0,
            'refund_amount': 0,
            'message': ''
        }
        
        if hours_until_appointment >= free_cancellation_hours:
            cancellation_result['message'] = "✅ Appointment cancelled successfully with full refund."
            cancellation_result['refund_amount'] = 100  # Full refund
        elif hours_until_appointment >= 2:
            cancellation_result['message'] = "✅ Appointment cancelled with partial refund."
            cancellation_result['refund_amount'] = 50  # Partial refund
            cancellation_result['cancellation_fee'] = 50
        else:
            cancellation_result['message'] = "✅ Appointment cancelled. No refund due to short notice."
            cancellation_result['cancellation_fee'] = 100
        
        return cancellation_result

# Integration helper functions for Rasa actions
def validate_appointment_from_rasa(tracker_data: Dict) -> Dict:
    """Helper function to validate appointment from Rasa tracker data"""
    
    rule_integration = RuleEngineIntegration()
    
    # Extract booking data from Rasa tracker
    booking_data = {
        'patient_name': tracker_data.get('patient_name'),
        'phone_number': tracker_data.get('phone_number'),
        'doctor_id': tracker_data.get('doctor_id', 1),
        'appointment_date': tracker_data.get('date'),
        'appointment_time': tracker_data.get('time'),
        'symptoms': tracker_data.get('symptoms'),
        'urgency_level': tracker_data.get('urgency_level', 'ROUTINE'),
        'appointment_type': tracker_data.get('appointment_type', 'consultation')
    }
    
    return rule_integration.validate_appointment_booking(booking_data)

def get_availability_from_rasa(doctor_id: int, days: int = 7) -> Dict:
    """Helper function to get doctor availability from Rasa"""
    
    rule_integration = RuleEngineIntegration()
    return rule_integration.get_doctor_availability(doctor_id, days)

# Example usage
if __name__ == "__main__":
    # Test the integration
    rule_integration = RuleEngineIntegration()
    
    # Sample booking data
    booking_data = {
        'patient_name': 'Rajesh Kumar',
        'phone_number': '9876543210',
        'doctor_id': 1,
        'appointment_date': '2024-01-20',
        'appointment_time': '10:30',
        'symptoms': 'chest pain',
        'urgency_level': 'ROUTINE'
    }
    
    # Validate appointment
    result = rule_integration.validate_appointment_booking(booking_data)
    print(json.dumps(result, indent=2, default=str))