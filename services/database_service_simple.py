#!/usr/bin/env python3
"""
Simple database service using direct PyMySQL connection
"""

import pymysql
import os
from dotenv import load_dotenv
from typing import List, Dict, Any
import logging

load_dotenv()
logger = logging.getLogger(__name__)

class SimpleDatabaseService:
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = pymysql.connect(
                host=os.getenv("MYSQL_HOST", "127.0.0.1"),
                port=int(os.getenv("MYSQL_PORT", "3306")),
                user=os.getenv("MYSQL_USER", "root"),
                password=os.getenv("MYSQL_PASSWORD", ""),
                database=os.getenv("MYSQL_DATABASE", "hospital_appointment_system"),
                cursorclass=pymysql.cursors.DictCursor
            )
            logger.info("✅ Simple database service connected")
        except Exception as e:
            logger.error(f"❌ Database connection failed: {e}")
            self.connection = None
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
    
    def get_all_doctors(self, limit: int = None) -> List[Dict[str, Any]]:
        """Get all doctors"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = "SELECT * FROM doctors WHERE is_active = 1"
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query)
            doctors = cursor.fetchall()
            cursor.close()
            return doctors
        except Exception as e:
            logger.error(f"Error getting doctors: {e}")
            return []
    
    def get_doctors_by_specialty(self, specialty: str) -> List[Dict[str, Any]]:
        """Get doctors by specialty"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM doctors 
                WHERE is_active = 1 AND specialty = %s
            """
            cursor.execute(query, (specialty.upper(),))
            doctors = cursor.fetchall()
            cursor.close()
            return doctors
        except Exception as e:
            logger.error(f"Error getting doctors by specialty: {e}")
            return []
    
    def search_doctors_by_name(self, name: str) -> List[Dict[str, Any]]:
        """Search doctors by name"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM doctors 
                WHERE is_active = 1 AND 
                (first_name LIKE %s OR last_name LIKE %s)
            """
            search_term = f"%{name}%"
            cursor.execute(query, (search_term, search_term))
            doctors = cursor.fetchall()
            cursor.close()
            return doctors
        except Exception as e:
            logger.error(f"Error searching doctors: {e}")
            return []
    
    def get_all_patients(self, limit: int = None) -> List[Dict[str, Any]]:
        """Get all patients"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = "SELECT * FROM patients"
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query)
            patients = cursor.fetchall()
            cursor.close()
            return patients
        except Exception as e:
            logger.error(f"Error getting patients: {e}")
            return []
    
    def get_all_clinics(self) -> List[Dict[str, Any]]:
        """Get all clinics"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT * FROM clinics")
            clinics = cursor.fetchall()
            cursor.close()
            return clinics
        except Exception as e:
            logger.error(f"Error getting clinics: {e}")
            return []
    
    def get_patient_by_phone(self, phone: str) -> Dict[str, Any]:
        """Get patient by phone number"""
        if not self.connection:
            return None
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM patients 
                WHERE phone = %s OR whatsapp_number = %s
            """
            cursor.execute(query, (phone, phone))
            patient = cursor.fetchone()
            cursor.close()
            return patient
        except Exception as e:
            logger.error(f"Error getting patient by phone: {e}")
            return None
    
    def get_patient_appointments(self, patient_id: int, upcoming_only: bool = False) -> List[Dict[str, Any]]:
        """Get patient appointments"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT a.*, d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                       c.name as clinic_name,
                       DATE(a.appointment_date) as appointment_date_only,
                       TIME(a.appointment_date) as appointment_time_only
                FROM appointments a
                JOIN doctors d ON a.doctor_id = d.id
                JOIN clinics c ON a.clinic_id = c.id
                WHERE a.patient_id = %s
            """
            
            if upcoming_only:
                query += " AND a.appointment_date > NOW() AND a.status IN ('SCHEDULED', 'CONFIRMED')"
            
            query += " ORDER BY a.appointment_date DESC"
            
            cursor.execute(query, (patient_id,))
            appointments = cursor.fetchall()
            cursor.close()
            return appointments
        except Exception as e:
            logger.error(f"Error getting patient appointments: {e}")
            return []
    
    def get_recent_appointments(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent appointments"""
        if not self.connection:
            return []
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT a.*, p.first_name as patient_first_name, p.last_name as patient_last_name,
                       d.first_name as doctor_first_name, d.last_name as doctor_last_name,
                       p.phone as patient_phone
                FROM appointments a
                JOIN patients p ON a.patient_id = p.id
                JOIN doctors d ON a.doctor_id = d.id
                ORDER BY a.created_at DESC
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            appointments = cursor.fetchall()
            cursor.close()
            return appointments
        except Exception as e:
            logger.error(f"Error getting recent appointments: {e}")
            return []
    
    def create_patient(self, patient_data: Dict[str, Any]) -> int:
        """Create a new patient and return patient ID"""
        if not self.connection:
            return None
        
        try:
            from datetime import date
            cursor = self.connection.cursor()
            query = """
                INSERT INTO patients (first_name, last_name, phone, email, whatsapp_number, 
                                    date_of_birth, gender, blood_group, address)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                patient_data['first_name'],
                patient_data['last_name'], 
                patient_data['phone'],
                patient_data.get('email', f"{patient_data['phone']}@whatsapp.com"),
                patient_data['phone'],
                patient_data.get('date_of_birth', date(1990, 1, 1)),  # Default DOB
                patient_data.get('gender', 'OTHER'),  # Default gender
                patient_data.get('blood_group', None),  # Optional
                patient_data.get('address', 'WhatsApp Registration')  # Default address
            ))
            self.connection.commit()
            patient_id = cursor.lastrowid
            cursor.close()
            return patient_id
        except Exception as e:
            logger.error(f"Error creating patient: {e}")
            return None
    
    def create_appointment(self, appointment_data: Dict[str, Any]) -> int:
        """Create a new appointment and return appointment ID"""
        if not self.connection:
            return None
        
        try:
            from datetime import datetime, time
            cursor = self.connection.cursor()
            
            # Combine date and time into datetime
            appointment_date = appointment_data['appointment_date']
            appointment_time_str = appointment_data.get('appointment_time', '10:00 AM')
            
            # Parse time string to time object
            try:
                if 'AM' in appointment_time_str or 'PM' in appointment_time_str:
                    appointment_time = datetime.strptime(appointment_time_str, '%I:%M %p').time()
                else:
                    appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
            except:
                appointment_time = time(10, 0)  # Default to 10:00 AM
            
            # Combine date and time
            appointment_datetime = datetime.combine(appointment_date, appointment_time)
            
            query = """
                INSERT INTO appointments (patient_id, doctor_id, clinic_id, appointment_date, 
                                        status, symptoms, notes, fee_amount, duration_minutes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                appointment_data['patient_id'],
                appointment_data['doctor_id'],
                appointment_data.get('clinic_id', 1),  # Default to clinic 1
                appointment_datetime,
                appointment_data.get('status', 'SCHEDULED'),
                appointment_data.get('symptoms', ''),
                appointment_data.get('notes', 'Booked via WhatsApp'),
                appointment_data.get('fee_amount', 500),  # Default fee
                appointment_data.get('duration_minutes', 30)  # Default 30 minutes
            ))
            self.connection.commit()
            appointment_id = cursor.lastrowid
            cursor.close()
            return appointment_id
        except Exception as e:
            logger.error(f"Error creating appointment: {e}")
            return None
    
    def get_doctor_by_name(self, name: str) -> Dict[str, Any]:
        """Get doctor by name"""
        if not self.connection:
            return None
        
        try:
            cursor = self.connection.cursor()
            query = """
                SELECT * FROM doctors 
                WHERE is_active = 1 AND 
                (first_name LIKE %s OR last_name LIKE %s OR 
                 CONCAT(first_name, ' ', last_name) LIKE %s)
                LIMIT 1
            """
            search_term = f"%{name}%"
            cursor.execute(query, (search_term, search_term, search_term))
            doctor = cursor.fetchone()
            cursor.close()
            return doctor
        except Exception as e:
            logger.error(f"Error getting doctor by name: {e}")
            return None
    
    def save_message_log(self, phone: str, message: str, direction: str):
        """Save message log for tracking"""
        if not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            # Check if message_logs table exists, if not skip logging
            cursor.execute("SHOW TABLES LIKE 'message_logs'")
            if cursor.fetchone():
                query = """
                    INSERT INTO message_logs (phone_number, message_text, direction, timestamp)
                    VALUES (%s, %s, %s, NOW())
                """
                cursor.execute(query, (phone, message, direction))
                self.connection.commit()
            cursor.close()
        except Exception as e:
            logger.debug(f"Message logging skipped: {e}")  # Use debug level since this is optional