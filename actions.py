from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker, FormValidationAction
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.types import DomainDict
from rasa_sdk.events import SlotSet, FollowupAction
import requests
import json
from datetime import datetime, timedelta
import re

# Import business rules engine
from rule_engine_integration import validate_appointment_from_rasa, get_availability_from_rasa

# Import database service
from services.database_service_mysql import DatabaseService

# Spring Boot backend URL
BACKEND_URL = "http://localhost:8080/api"

class ActionBookAppointment(Action):
    def name(self) -> Text:
        return "action_book_appointment"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Get slot values
        patient_name = tracker.get_slot("patient_name")
        doctor_name = tracker.get_slot("doctor_name")
        date = tracker.get_slot("date")
        time = tracker.get_slot("time")
        symptoms = tracker.get_slot("symptoms")
        phone_number = tracker.sender_id  # WhatsApp phone number
        
        # Prepare data for business rules validation
        tracker_data = {
            'patient_name': patient_name,
            'phone_number': phone_number,
            'doctor_name': doctor_name,
            'date': date,
            'time': time,
            'symptoms': symptoms,
            'urgency_level': tracker.get_slot("urgency_level") or "ROUTINE",
            'appointment_type': tracker.get_slot("appointment_type") or "consultation"
        }
        
        # Validate appointment using business rules engine
        try:
            validation_result = validate_appointment_from_rasa(tracker_data)
            
            if not validation_result.get('is_valid', False):
                # Handle validation failures
                violations = validation_result.get('violations', [])
                alternatives = validation_result.get('alternatives', [])
                
                error_message = validation_result.get('message', 'Appointment booking failed validation.')
                
                if alternatives:
                    error_message += "\n\n🔄 **Alternative Options:**\n"
                    for alt in alternatives[:2]:  # Show top 2 alternatives
                        error_message += f"• {alt.get('suggestion', '')}\n"
                
                dispatcher.utter_message(text=error_message)
                return []
            
            # Handle warnings and override requirements
            if validation_result.get('override_required', False):
                dispatcher.utter_message(
                    text="⚠️ **Supervisor Approval Required**\n\n"
                         "This appointment requires special approval due to:\n"
                         f"• {'; '.join(validation_result.get('warnings', []))}\n\n"
                         "Please contact our reception at +91-11-2345-6789 for assistance."
                )
                return []
            
            # Handle emergency escalation
            if validation_result.get('emergency_escalation', False):
                dispatcher.utter_message(
                    text="🚨 **Emergency Appointment Processing**\n\n"
                         "Your urgent request is being processed with priority.\n"
                         "Emergency protocols have been activated.\n\n"
                         "📞 **Immediate Assistance:** +91-11-2345-6789"
                )
        
        except Exception as e:
            dispatcher.utter_message(
                text="⚠️ **System Validation Error**\n\n"
                     "We're experiencing technical difficulties with appointment validation.\n\n"
                     "📞 **Please call directly:** +91-11-2345-6789\n"
                     "🏥 **Or visit:** Reception Desk, Ground Floor"
            )
            return []
        
        # Prepare appointment data for backend
        appointment_data = {
            "patientName": patient_name,
            "doctorName": doctor_name,
            "appointmentDate": date,
            "appointmentTime": time,
            "symptoms": symptoms,
            "phoneNumber": phone_number,
            "bookingSource": "WHATSAPP",
            "validationResult": validation_result  # Include validation metadata
        }
        
        try:
            # Call Spring Boot API to book appointment
            response = requests.post(
                f"{BACKEND_URL}/appointments/book",
                json=appointment_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                appointment_id = result.get("appointmentId")
                
                # Show warnings if any
                warnings = validation_result.get('warnings', [])
                warning_text = ""
                if warnings:
                    warning_text = f"\n\n⚠️ **Please Note:**\n• {'; '.join(warnings[:2])}"
                
                dispatcher.utter_message(
                    text=f"✅ **Appointment Booked Successfully!**\n\n"
                         f"📋 **Appointment Details:**\n"
                         f"📝 ID: {appointment_id}\n"
                         f"👤 Patient: {patient_name}\n"
                         f"👨‍⚕️ Doctor: {doctor_name}\n"
                         f"📅 Date: {date}\n"
                         f"🕐 Time: {time}\n"
                         f"💰 Fee: ₹{result.get('consultationFee', 'TBD')}\n"
                         f"📍 Location: {result.get('clinicLocation', 'TBD')}"
                         f"{warning_text}\n\n"
                         f"📱 **What's Next:**\n"
                         f"• Reminder 24 hours before\n"
                         f"• Reminder 1 hour before\n"
                         f"• SMS with location details\n\n"
                         f"Need anything else? Type \"MENU\" for options."
                )
                
                return [SlotSet("appointment_id", appointment_id)]
            else:
                error_msg = response.json().get("message", "Booking failed")
                dispatcher.utter_message(
                    text=f"❌ **Booking Failed**\n\n"
                         f"Sorry, I couldn't complete your appointment booking.\n"
                         f"**Reason:** {error_msg}\n\n"
                         f"📞 **Please try:**\n"
                         f"• Call our helpline: +91-11-2345-6789\n"
                         f"• Visit reception desk\n"
                         f"• Try booking for a different time"
                )
                
        except requests.exceptions.Timeout:
            dispatcher.utter_message(
                text="⏱️ **Booking Timeout**\n\n"
                     "The booking is taking longer than expected.\n\n"
                     "📞 **Please call:** +91-11-2345-6789\n"
                     "Your appointment details have been noted and our staff will assist you."
            )
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Technical Issue**\n\n"
                     "We're experiencing technical difficulties.\n\n"
                     "📞 **Immediate Help:** +91-11-2345-6789\n"
                     "🏥 **Visit Us:** Reception Desk, Ground Floor\n\n"
                     "For emergencies, call 108 or visit Emergency Department (24/7)."
            )
        
        return []

class ActionCancelAppointment(Action):
    def name(self) -> Text:
        return "action_cancel_appointment"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        phone_number = tracker.sender_id
        appointment_id = tracker.get_slot("appointment_id")
        doctor_name = tracker.get_slot("doctor_name")
        date = tracker.get_slot("date")
        
        try:
            # Build query parameters
            params = {"phoneNumber": phone_number}
            if appointment_id:
                params["appointmentId"] = appointment_id
            if doctor_name:
                params["doctorName"] = doctor_name
            if date:
                params["date"] = date
            
            response = requests.delete(
                f"{BACKEND_URL}/appointments/cancel",
                params=params
            )
            
            if response.status_code == 200:
                result = response.json()
                dispatcher.utter_message(
                    text=f"✅ Appointment cancelled successfully!\n\n"
                         f"📋 Cancelled Appointment: {result.get('appointmentNumber')}\n"
                         f"👨‍⚕️ Doctor: {result.get('doctorName')}\n"
                         f"📅 Date: {result.get('appointmentDate')}\n\n"
                         f"If you need to book a new appointment, just let me know!"
                )
            else:
                error_msg = response.json().get("message", "Cancellation failed")
                dispatcher.utter_message(text=f"❌ {error_msg}")
                
        except Exception as e:
            dispatcher.utter_message(
                text="❌ Sorry, there was a technical issue. Please try again later."
            )
        
        return []

class ActionRescheduleAppointment(Action):
    def name(self) -> Text:
        return "action_reschedule_appointment"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        phone_number = tracker.sender_id
        appointment_id = tracker.get_slot("appointment_id")
        new_date = tracker.get_slot("date")
        new_time = tracker.get_slot("time")
        
        reschedule_data = {
            "phoneNumber": phone_number,
            "appointmentId": appointment_id,
            "newDate": new_date,
            "newTime": new_time
        }
        
        try:
            response = requests.put(
                f"{BACKEND_URL}/appointments/reschedule",
                json=reschedule_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                dispatcher.utter_message(
                    text=f"✅ Appointment rescheduled successfully!\n\n"
                         f"📋 Appointment ID: {result.get('appointmentNumber')}\n"
                         f"👨‍⚕️ Doctor: {result.get('doctorName')}\n"
                         f"📅 New Date: {new_date}\n"
                         f"🕐 New Time: {new_time}\n\n"
                         f"📱 You'll receive updated reminders."
                )
            else:
                error_msg = response.json().get("message", "Rescheduling failed")
                dispatcher.utter_message(text=f"❌ {error_msg}")
                
        except Exception as e:
            dispatcher.utter_message(
                text="❌ Sorry, there was a technical issue. Please try again later."
            )
        
        return []

class ActionCheckDoctorAvailability(Action):
    def name(self) -> Text:
        return "action_check_doctor_availability"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        doctor_name = tracker.get_slot("doctor_name")
        doctor_specialty = tracker.get_slot("doctor_specialty")
        date = tracker.get_slot("date")
        
        try:
            # Use business rules engine for availability checking
            doctor_id = self._get_doctor_id_by_name_or_specialty(doctor_name, doctor_specialty)
            
            if doctor_id:
                availability_result = get_availability_from_rasa(doctor_id, days=7)
                
                if availability_result.get('availability'):
                    slots_text = self._format_availability_slots(availability_result['availability'])
                    
                    dispatcher.utter_message(
                        text=f"🗓️ **Available appointments with {availability_result['doctor_name']}:**\n\n"
                             f"{slots_text}\n\n"
                             f"💡 **Quick Booking:**\n"
                             f"Just say the time you prefer (e.g., \"Book 10 AM tomorrow\")\n\n"
                             f"Which slot works best for you?"
                    )
                else:
                    dispatcher.utter_message(
                        text=f"😔 **No available slots found** for {doctor_name or doctor_specialty}.\n\n"
                             f"🔄 **Alternative Options:**\n"
                             f"• Check different dates (next week)\n"
                             f"• See other doctors in same specialty\n"
                             f"• Join waiting list for cancellations\n\n"
                             f"Would you like me to suggest alternatives?"
                    )
            else:
                dispatcher.utter_message(
                    text=f"❌ **Doctor not found:** {doctor_name or doctor_specialty}\n\n"
                         f"💡 **Please try:**\n"
                         f"• Check spelling of doctor's name\n"
                         f"• Use specialty instead (e.g., \"cardiologist\")\n"
                         f"• Browse all available doctors\n\n"
                         f"Type \"show doctors\" to see all available doctors."
                )
        
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to check availability right now.**\n\n"
                     f"📞 **Please try:**\n"
                     f"• Call our helpline: +91-11-2345-6789\n"
                     f"• Visit our website\n"
                     f"• Try again in a few minutes\n\n"
                     f"For urgent appointments, visit Emergency Department (24/7)."
            )
        
        return []
    
    def _get_doctor_id_by_name_or_specialty(self, doctor_name: str, doctor_specialty: str) -> int:
        """Get doctor ID by name or specialty (mock implementation)"""
        # In real implementation, this would query the database
        if doctor_name:
            # Simple mapping for demo
            doctor_mapping = {
                'dr. patel': 1,
                'dr. sharma': 2,
                'dr. gupta': 3,
                'dr. singh': 4
            }
            return doctor_mapping.get(doctor_name.lower(), 1)
        elif doctor_specialty:
            # Return first doctor of that specialty
            return 1
        return None
    
    def _format_availability_slots(self, availability: List[Dict]) -> str:
        """Format availability slots for display"""
        formatted_slots = []
        
        for day_availability in availability[:3]:  # Show next 3 days
            date = day_availability['date']
            day_name = day_availability['day_name']
            slots = day_availability['slots']
            
            available_slots = [slot for slot in slots if slot['available']][:4]  # Show max 4 slots per day
            
            if available_slots:
                slot_times = [slot['time'] for slot in available_slots]
                formatted_slots.append(f"📅 **{day_name} ({date}):**\n   {' • '.join(slot_times)}")
        
        return '\n\n'.join(formatted_slots) if formatted_slots else "No available slots in the next few days."

class ActionGetClinicTimings(Action):
    def name(self) -> Text:
        return "action_get_clinic_timings"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        department = tracker.get_slot("department")
        
        try:
            params = {}
            if department:
                params["department"] = department
            
            response = requests.get(
                f"{BACKEND_URL}/hospital/timings",
                params=params
            )
            
            if response.status_code == 200:
                timings = response.json()
                
                if department:
                    dept_timing = timings.get("departmentTimings", {})
                    dispatcher.utter_message(
                        text=f"🏥 {department.title()} Department Timings:\n\n"
                             f"🌅 Morning: {dept_timing.get('morningStart')} - {dept_timing.get('morningEnd')}\n"
                             f"🌆 Evening: {dept_timing.get('eveningStart')} - {dept_timing.get('eveningEnd')}\n"
                             f"📞 Contact: {dept_timing.get('phone', 'N/A')}"
                    )
                else:
                    general_timings = timings.get("generalTimings", {})
                    dispatcher.utter_message(
                        text=f"🏥 City Hospital Timings:\n\n"
                             f"🌅 OPD Morning: {general_timings.get('opdMorningStart')} - {general_timings.get('opdMorningEnd')}\n"
                             f"🌆 OPD Evening: {general_timings.get('opdEveningStart')} - {general_timings.get('opdEveningEnd')}\n"
                             f"🚨 Emergency: 24/7\n"
                             f"🔬 Lab: {general_timings.get('labStart')} - {general_timings.get('labEnd')}\n"
                             f"💊 Pharmacy: {general_timings.get('pharmacyStart')} - {general_timings.get('pharmacyEnd')}"
                    )
            else:
                dispatcher.utter_message(
                    text="❌ Unable to fetch timings. Please try again."
                )
                
        except Exception as e:
            dispatcher.utter_message(
                text="🏥 General Hospital Timings:\n\n"
                     "🌅 Morning: 8:00 AM - 12:00 PM\n"
                     "🌆 Evening: 4:00 PM - 8:00 PM\n"
                     "🚨 Emergency: 24/7"
            )
        
        return []

class ActionGetAppointmentDetails(Action):
    def name(self) -> Text:
        return "action_get_appointment_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        phone_number = tracker.sender_id
        
        try:
            response = requests.get(
                f"{BACKEND_URL}/appointments/patient/{phone_number}"
            )
            
            if response.status_code == 200:
                appointments = response.json()
                
                if appointments:
                    appointments_text = ""
                    for i, apt in enumerate(appointments, 1):
                        status_emoji = {
                            "SCHEDULED": "📅",
                            "CONFIRMED": "✅", 
                            "COMPLETED": "✔️",
                            "CANCELLED": "❌"
                        }.get(apt.get("status"), "📋")
                        
                        appointments_text += f"{i}. {status_emoji} {apt.get('appointmentNumber')}\n"
                        appointments_text += f"   👨‍⚕️ Dr. {apt.get('doctorName')}\n"
                        appointments_text += f"   📅 {apt.get('appointmentDate')} at {apt.get('appointmentTime')}\n"
                        appointments_text += f"   📍 {apt.get('clinicName', 'TBD')}\n\n"
                    
                    dispatcher.utter_message(
                        text=f"📋 Your Appointments:\n\n{appointments_text}"
                             f"Need to cancel or reschedule any appointment?"
                    )
                else:
                    dispatcher.utter_message(
                        text="📋 No appointments found.\n\n"
                             "Would you like to book a new appointment?"
                    )
                    return [FollowupAction("utter_ask_doctor_name")]
            else:
                dispatcher.utter_message(
                    text="❌ Unable to fetch your appointments. Please try again."
                )
                
        except Exception as e:
            dispatcher.utter_message(
                text="❌ Sorry, there was a technical issue fetching your appointments."
            )
        
        return []

class ActionGetDoctorInfo(Action):
    def name(self) -> Text:
        return "action_get_doctor_info"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        doctor_name = tracker.get_slot("doctor_name")
        
        try:
            response = requests.get(
                f"{BACKEND_URL}/doctors/info",
                params={"doctorName": doctor_name}
            )
            
            if response.status_code == 200:
                doctor_info = response.json()
                
                specializations = ", ".join(doctor_info.get("specializations", []))
                languages = ", ".join(doctor_info.get("languagesSpoken", ["English"]))
                
                dispatcher.utter_message(
                    text=f"👨‍⚕️ Dr. {doctor_info.get('fullName')}\n\n"
                         f"🎓 Qualification: {doctor_info.get('qualification')}\n"
                         f"🏥 Department: {doctor_info.get('departmentName')}\n"
                         f"⭐ Specialization: {specializations}\n"
                         f"📅 Experience: {doctor_info.get('experienceYears')} years\n"
                         f"💰 Consultation Fee: ₹{doctor_info.get('consultationFee')}\n"
                         f"🗣️ Languages: {languages}\n"
                         f"📍 Clinic: {doctor_info.get('clinicName', 'OPD')}\n\n"
                         f"Would you like to book an appointment?"
                )
            else:
                dispatcher.utter_message(
                    text=f"❌ Sorry, I couldn't find information for {doctor_name}.\n\n"
                         f"Please check the doctor's name or try searching by specialty."
                )
                
        except Exception as e:
            dispatcher.utter_message(
                text="❌ Sorry, there was a technical issue fetching doctor information."
            )
        
        return []

class ActionHandleEmergency(Action):
    def name(self) -> Text:
        return "action_handle_emergency"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Set urgency level to urgent
        return [SlotSet("urgency_level", "urgent")]

class ValidateAppointmentForm(FormValidationAction):
    def name(self) -> Text:
        return "validate_appointment_form"

    def validate_patient_name(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
    ) -> Dict[Text, Any]:
        """Validate patient name."""
        if slot_value and len(slot_value.strip()) >= 2:
            return {"patient_name": slot_value.strip().title()}
        else:
            dispatcher.utter_message(text="Please provide a valid name (at least 2 characters).")
            return {"patient_name": None}

    def validate_doctor_name(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
    ) -> Dict[Text, Any]:
        """Validate doctor name."""
        if slot_value:
            # Here you could call API to validate doctor exists
            return {"doctor_name": slot_value}
        else:
            dispatcher.utter_message(text="Please provide a doctor name or specialty.")
            return {"doctor_name": None}

    def validate_date(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
    ) -> Dict[Text, Any]:
        """Validate appointment date."""
        if slot_value:
            # Here you could add date validation logic
            # Convert relative dates like "tomorrow", "next Monday" to actual dates
            return {"date": slot_value}
        else:
            dispatcher.utter_message(text="Please provide a valid date.")
            return {"date": None}

    def validate_time(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
    ) -> Dict[Text, Any]:
        """Validate appointment time."""
        if slot_value:
            # Here you could add time validation logic
            return {"time": slot_value}
        else:
            dispatcher.utter_message(text="Please provide a preferred time.")
            return {"time": None}

    def validate_symptoms(
        self,
        slot_value: Any,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: DomainDict,
    ) -> Dict[Text, Any]:
        """Validate symptoms."""
        if slot_value and len(slot_value.strip()) >= 3:
            return {"symptoms": slot_value.strip()}
        else:
            dispatcher.utter_message(text="Please briefly describe your symptoms or reason for visit.")
            return {"symptoms": None}

class ActionShowDoctors(Action):
    def name(self) -> Text:
        return "action_show_doctors"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        doctor_specialty = tracker.get_slot("doctor_specialty")
        
        try:
            db_service = DatabaseService()
            
            if doctor_specialty:
                # Filter by specialty
                doctors = db_service.get_doctors_by_specialty(doctor_specialty)
                if doctors:
                    doctors_text = f"🏥 **{doctor_specialty.title()} Doctors:**\n\n"
                else:
                    doctors_text = f"❌ **No {doctor_specialty} doctors found.**\n\n"
            else:
                # Show all doctors
                doctors = db_service.get_all_doctors()
                doctors_text = "👨‍⚕️ **All Available Doctors:**\n\n"
            
            if doctors:
                for i, doctor in enumerate(doctors[:10], 1):  # Limit to 10 doctors
                    specialty_display = doctor.specialty.value.replace('_', ' ').title()
                    doctors_text += f"{i}. **Dr. {doctor.first_name} {doctor.last_name}**\n"
                    doctors_text += f"   🎓 {specialty_display}\n"
                    doctors_text += f"   💰 Fee: ₹{doctor.consultation_fee}\n"
                    doctors_text += f"   📞 {doctor.phone}\n"
                    doctors_text += f"   🏥 {doctor.clinic.name if doctor.clinic else 'Main Hospital'}\n\n"
                
                if len(doctors) > 10:
                    doctors_text += f"... and {len(doctors) - 10} more doctors.\n\n"
                
                doctors_text += "💡 **To book appointment:**\n"
                doctors_text += "Say \"Book appointment with Dr. [Name]\" or call (555) 123-4567"
            else:
                doctors_text += "No doctors found in our database.\n\n"
                doctors_text += "📞 **Contact:** (555) 123-4567 for assistance."
            
            dispatcher.utter_message(text=doctors_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to fetch doctors list right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for doctor information."
            )
        
        return []

class ActionShowAppointments(Action):
    def name(self) -> Text:
        return "action_show_appointments"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        phone_number = tracker.sender_id
        doctor_name = tracker.get_slot("doctor_name")
        date = tracker.get_slot("date")
        
        try:
            db_service = DatabaseService()
            
            # Get patient by phone number
            patient = db_service.get_patient_by_phone(phone_number)
            
            if patient:
                # Show patient's appointments
                appointments = db_service.get_patient_appointments(patient.id, upcoming_only=False)
                
                if appointments:
                    appointments_text = f"📋 **Your Appointments ({patient.first_name}):**\n\n"
                    
                    for i, apt in enumerate(appointments[:5], 1):  # Show last 5 appointments
                        status_emoji = {
                            "SCHEDULED": "📅",
                            "CONFIRMED": "✅", 
                            "COMPLETED": "✔️",
                            "CANCELLED": "❌"
                        }.get(apt.status, "📋")
                        
                        apt_date = apt.appointment_date.strftime("%d/%m/%Y")
                        apt_time = apt.appointment_time.strftime("%I:%M %p") if apt.appointment_time else "TBD"
                        
                        appointments_text += f"{i}. {status_emoji} **{apt.status}**\n"
                        appointments_text += f"   👨‍⚕️ Dr. {apt.doctor.first_name} {apt.doctor.last_name}\n"
                        appointments_text += f"   📅 {apt_date} at {apt_time}\n"
                        appointments_text += f"   🏥 {apt.doctor.clinic.name if apt.doctor.clinic else 'Main Hospital'}\n"
                        appointments_text += f"   💰 Fee: ₹{apt.doctor.consultation_fee}\n\n"
                    
                    appointments_text += "💡 **Need help?** Call (555) 123-4567"
                else:
                    appointments_text = f"📋 **No appointments found for {patient.first_name}.**\n\n"
                    appointments_text += "Would you like to book a new appointment?"
            else:
                # Show general appointments (for staff/admin view)
                if doctor_name:
                    appointments = db_service.get_appointments_by_doctor_name(doctor_name)
                    appointments_text = f"📋 **Appointments for Dr. {doctor_name}:**\n\n"
                elif date:
                    appointments = db_service.get_appointments_by_date(date)
                    appointments_text = f"📋 **Appointments for {date}:**\n\n"
                else:
                    appointments = db_service.get_recent_appointments(limit=10)
                    appointments_text = "📋 **Recent Appointments:**\n\n"
                
                if appointments:
                    for i, apt in enumerate(appointments[:10], 1):
                        status_emoji = {
                            "SCHEDULED": "📅",
                            "CONFIRMED": "✅", 
                            "COMPLETED": "✔️",
                            "CANCELLED": "❌"
                        }.get(apt.status, "📋")
                        
                        apt_date = apt.appointment_date.strftime("%d/%m/%Y")
                        apt_time = apt.appointment_time.strftime("%I:%M %p") if apt.appointment_time else "TBD"
                        
                        appointments_text += f"{i}. {status_emoji} {apt.patient.first_name} {apt.patient.last_name}\n"
                        appointments_text += f"   👨‍⚕️ Dr. {apt.doctor.first_name} {apt.doctor.last_name}\n"
                        appointments_text += f"   📅 {apt_date} at {apt_time}\n"
                        appointments_text += f"   📞 {apt.patient.phone}\n\n"
                else:
                    appointments_text += "No appointments found.\n\n"
            
            dispatcher.utter_message(text=appointments_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to fetch appointments right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for appointment information."
            )
        
        return []

class ActionShowPatients(Action):
    def name(self) -> Text:
        return "action_show_patients"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            db_service = DatabaseService()
            patients = db_service.get_all_patients(limit=10)
            
            if patients:
                patients_text = "👥 **Registered Patients:**\n\n"
                
                for i, patient in enumerate(patients, 1):
                    patients_text += f"{i}. **{patient.first_name} {patient.last_name}**\n"
                    patients_text += f"   📞 {patient.phone}\n"
                    patients_text += f"   📧 {patient.email}\n"
                    patients_text += f"   🎂 Age: {patient.age if hasattr(patient, 'age') else 'N/A'}\n\n"
                
                patients_text += "💡 **For patient details:** Call (555) 123-4567"
            else:
                patients_text = "👥 **No patients found in database.**\n\n"
                patients_text += "📞 **Contact:** (555) 123-4567 for assistance."
            
            dispatcher.utter_message(text=patients_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to fetch patients list right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for patient information."
            )
        
        return []

class ActionShowClinics(Action):
    def name(self) -> Text:
        return "action_show_clinics"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        try:
            db_service = DatabaseService()
            clinics = db_service.get_all_clinics()
            
            if clinics:
                clinics_text = "🏥 **Available Clinics/Departments:**\n\n"
                
                for i, clinic in enumerate(clinics, 1):
                    doctor_count = len(clinic.doctors) if clinic.doctors else 0
                    clinics_text += f"{i}. **{clinic.name}**\n"
                    clinics_text += f"   📍 {clinic.address}\n"
                    clinics_text += f"   📞 {clinic.phone}\n"
                    clinics_text += f"   👨‍⚕️ {doctor_count} doctors available\n\n"
                
                clinics_text += "💡 **To book appointment:** Call (555) 123-4567"
            else:
                clinics_text = "🏥 **No clinics found in database.**\n\n"
                clinics_text += "📞 **Contact:** (555) 123-4567 for assistance."
            
            dispatcher.utter_message(text=clinics_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to fetch clinics list right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for clinic information."
            )
        
        return []

class ActionSearchDoctor(Action):
    def name(self) -> Text:
        return "action_search_doctor"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        doctor_name = tracker.get_slot("doctor_name")
        doctor_specialty = tracker.get_slot("doctor_specialty")
        
        try:
            db_service = DatabaseService()
            doctors = []
            
            if doctor_name:
                # Search by name
                doctors = db_service.search_doctors_by_name(doctor_name)
                search_term = f"Dr. {doctor_name}"
            elif doctor_specialty:
                # Search by specialty
                doctors = db_service.get_doctors_by_specialty(doctor_specialty)
                search_term = doctor_specialty
            else:
                dispatcher.utter_message(
                    text="❌ **Please specify doctor name or specialty to search.**\n\n"
                         "Example: \"Search for Dr. Smith\" or \"Find cardiologist\""
                )
                return []
            
            if doctors:
                doctors_text = f"🔍 **Search Results for '{search_term}':**\n\n"
                
                for i, doctor in enumerate(doctors[:5], 1):  # Show top 5 results
                    specialty_display = doctor.specialty.value.replace('_', ' ').title()
                    doctors_text += f"{i}. **Dr. {doctor.first_name} {doctor.last_name}**\n"
                    doctors_text += f"   🎓 {specialty_display}\n"
                    doctors_text += f"   💰 Fee: ₹{doctor.consultation_fee}\n"
                    doctors_text += f"   📞 {doctor.phone}\n"
                    doctors_text += f"   🏥 {doctor.clinic.name if doctor.clinic else 'Main Hospital'}\n"
                    doctors_text += f"   ⭐ Experience: {doctor.years_experience} years\n\n"
                
                doctors_text += "💡 **To book:** Say \"Book appointment with Dr. [Name]\""
            else:
                doctors_text = f"❌ **No doctors found for '{search_term}'.**\n\n"
                doctors_text += "💡 **Try:**\n"
                doctors_text += "• Check spelling\n"
                doctors_text += "• Use specialty (cardiologist, orthopedic, etc.)\n"
                doctors_text += "• Say \"show all doctors\" to browse\n\n"
                doctors_text += "📞 **Need help?** Call (555) 123-4567"
            
            dispatcher.utter_message(text=doctors_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to search doctors right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for doctor information."
            )
        
        return []

class ActionGetDoctorSchedule(Action):
    def name(self) -> Text:
        return "action_get_doctor_schedule"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        doctor_name = tracker.get_slot("doctor_name")
        doctor_specialty = tracker.get_slot("doctor_specialty")
        
        try:
            db_service = DatabaseService()
            
            if doctor_name:
                doctors = db_service.search_doctors_by_name(doctor_name)
                search_term = f"Dr. {doctor_name}"
            elif doctor_specialty:
                doctors = db_service.get_doctors_by_specialty(doctor_specialty)
                search_term = f"{doctor_specialty} doctors"
            else:
                dispatcher.utter_message(
                    text="❌ **Please specify doctor name or specialty.**\n\n"
                         "Example: \"Dr. Smith schedule\" or \"Cardiologist timings\""
                )
                return []
            
            if doctors:
                schedule_text = f"🗓️ **Schedule for {search_term}:**\n\n"
                
                for doctor in doctors[:3]:  # Show schedule for top 3 doctors
                    schedule_text += f"👨‍⚕️ **Dr. {doctor.first_name} {doctor.last_name}**\n"
                    schedule_text += f"🎓 {doctor.specialty.value.replace('_', ' ').title()}\n"
                    schedule_text += f"🏥 {doctor.clinic.name if doctor.clinic else 'Main Hospital'}\n"
                    
                    # Mock schedule (in real app, you'd have a schedule table)
                    schedule_text += f"📅 **Working Days:** Monday - Saturday\n"
                    schedule_text += f"🌅 **Morning:** 9:00 AM - 1:00 PM\n"
                    schedule_text += f"🌆 **Evening:** 4:00 PM - 8:00 PM\n"
                    schedule_text += f"📞 **Appointment:** (555) 123-4567\n\n"
                
                schedule_text += "💡 **To book appointment:** Call (555) 123-4567"
            else:
                schedule_text = f"❌ **No schedule found for '{search_term}'.**\n\n"
                schedule_text += "📞 **Contact:** (555) 123-4567 for schedule information."
            
            dispatcher.utter_message(text=schedule_text)
            db_service.close()
            
        except Exception as e:
            dispatcher.utter_message(
                text="❌ **Unable to fetch schedule right now.**\n\n"
                     "📞 **Please call:** (555) 123-4567\n"
                     "🏥 **Or visit:** Reception Desk for schedule information."
            )
        
        return []