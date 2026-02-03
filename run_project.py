#!/usr/bin/env python3
"""
Project Runner Script
Provides easy commands to run different parts of the hospital appointment system
"""

import subprocess
import sys
import os
import argparse
import time
from pathlib import Path

def run_api_server():
    """Run the FastAPI server"""
    print("🚀 Starting Hospital API Server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🛑 Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 API Server stopped")
    except Exception as e:
        print(f"❌ Error running API server: {e}")

def run_reminder_scheduler():
    """Run the appointment reminder scheduler"""
    print("⏰ Starting Appointment Reminder Scheduler...")
    print("📱 Make sure to scan WhatsApp QR code when prompted")
    print("🔄 Scheduler will check every minute for appointments")
    print("🛑 Press Ctrl+C to stop\n")
    
    try:
        subprocess.run([sys.executable, "run_reminder_scheduler.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Reminder Scheduler stopped")
    except Exception as e:
        print(f"❌ Error running reminder scheduler: {e}")

def run_whatsapp_listener():
    """Run standalone WhatsApp listener"""
    print("📱 Starting WhatsApp Listener...")
    print("🔄 Will monitor and respond to WhatsApp messages")
    print("🛑 Press Ctrl+C to stop\n")
    
    try:
        from services.whatsapp_selenium import main as whatsapp_main
        whatsapp_main()
    except KeyboardInterrupt:
        print("\n👋 WhatsApp Listener stopped")
    except Exception as e:
        print(f"❌ Error running WhatsApp listener: {e}")

def setup_database():
    """Setup database with sample data"""
    print("🗄️ Setting up database...")
    
    try:
        subprocess.run([sys.executable, "sample_data.py"], check=True)
        print("✅ Database setup completed")
    except Exception as e:
        print(f"❌ Database setup failed: {e}")

def run_tests():
    """Run project tests"""
    print("🧪 Running tests...")
    
    try:
        subprocess.run([sys.executable, "test_rasa_integration.py"], check=True)
        print("✅ Tests completed")
    except Exception as e:
        print(f"❌ Tests failed: {e}")

def show_status():
    """Show project status and information"""
    print("📊 Hospital Appointment System Status")
    print("=" * 40)
    
    # Check database
    try:
        from database import get_db_session
        from models import Clinic, Doctor, Patient, Appointment
        
        db = get_db_session()
        
        clinic_count = db.query(Clinic).count()
        doctor_count = db.query(Doctor).count()
        patient_count = db.query(Patient).count()
        appointment_count = db.query(Appointment).count()
        
        print(f"🏥 Clinics: {clinic_count}")
        print(f"👨‍⚕️ Doctors: {doctor_count}")
        print(f"👤 Patients: {patient_count}")
        print(f"📅 Appointments: {appointment_count}")
        
        db.close()
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
    
    # Check files
    important_files = [
        "main.py",
        "database.py",
        "appointment_reminder_scheduler.py",
        "requirements.txt"
    ]
    
    print("\n📁 Important Files:")
    for file in important_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} (missing)")

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description="Hospital Appointment System Runner")
    parser.add_argument("command", choices=[
        "api", "scheduler", "whatsapp", "setup-db", "test", "status", "help"
    ], help="Command to run")
    
    if len(sys.argv) == 1:
        print("🏥 Hospital Appointment Booking System")
        print("=" * 40)
        print("Available commands:")
        print("  api        - Run FastAPI server")
        print("  scheduler  - Run appointment reminder scheduler")
        print("  whatsapp   - Run WhatsApp listener")
        print("  setup-db   - Setup database with sample data")
        print("  test       - Run tests")
        print("  status     - Show system status")
        print("  help       - Show this help")
        print("\nUsage: python run_project.py <command>")
        return
    
    args = parser.parse_args()
    
    if args.command == "api":
        run_api_server()
    elif args.command == "scheduler":
        run_reminder_scheduler()
    elif args.command == "whatsapp":
        run_whatsapp_listener()
    elif args.command == "setup-db":
        setup_database()
    elif args.command == "test":
        run_tests()
    elif args.command == "status":
        show_status()
    elif args.command == "help":
        parser.print_help()

if __name__ == "__main__":
    main()