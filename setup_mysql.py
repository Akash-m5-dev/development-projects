#!/usr/bin/env python3
"""
MySQL Database Setup for Hospital Appointment System
"""

import subprocess
import sys
import os
from getpass import getpass

def install_mysql_dependencies():
    """Install MySQL Python dependencies"""
    print("📦 Installing MySQL dependencies...")
    
    packages = [
        "pymysql",
        "cryptography",
        "mysql-connector-python"
    ]
    
    for package in packages:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", package], 
                         check=True, capture_output=True)
            print(f"✅ {package} installed")
        except Exception as e:
            print(f"❌ Failed to install {package}: {e}")

def create_env_file():
    """Create .env file with MySQL configuration"""
    print("\n🔧 MySQL Configuration")
    print("=" * 30)
    
    # Get MySQL credentials
    mysql_host = input("MySQL Host (default: localhost): ").strip() or "localhost"
    mysql_port = input("MySQL Port (default: 3306): ").strip() or "3306"
    mysql_user = input("MySQL Username (default: root): ").strip() or "root"
    mysql_password = getpass("MySQL Password: Balu@2000")
    mysql_database = input("Database Name (default: hospital_appointment_system): ").strip() or "hospital_appointment_system"
    
    env_content = f"""# Hospital Appointment System - MySQL Configuration

# MySQL Database Configuration
MYSQL_HOST={mysql_host}
MYSQL_PORT={mysql_port}
MYSQL_USER={mysql_user}
MYSQL_PASSWORD={mysql_password}
MYSQL_DATABASE={mysql_database}

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# WhatsApp Configuration
WHATSAPP_HEADLESS=false
WHATSAPP_SESSION_PATH=./whatsapp_session

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=app.log

# Reminder Configuration
REMINDER_HOURS_AHEAD=24
REMINDER_CHECK_INTERVAL=60
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env file with MySQL configuration")
    return {
        'host': mysql_host,
        'port': mysql_port,
        'user': mysql_user,
        'password': mysql_password,
        'database': mysql_database
    }

def test_mysql_connection(config):
    """Test MySQL connection"""
    print("\n🔍 Testing MySQL Connection...")
    
    try:
        # Set environment variables
        os.environ['MYSQL_HOST'] = config['host']
        os.environ['MYSQL_PORT'] = config['port']
        os.environ['MYSQL_USER'] = config['user']
        os.environ['MYSQL_PASSWORD'] = config['password']
        os.environ['MYSQL_DATABASE'] = config['database']
        
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Test connection
        if db_manager.test_connection():
            print("✅ MySQL connection successful")
            return True
        else:
            print("❌ MySQL connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection: {e}")
        return False

def setup_database(config):
    """Setup MySQL database and tables"""
    print("\n🗄️ Setting up MySQL Database...")
    
    try:
        # Set environment variables
        os.environ['MYSQL_HOST'] = config['host']
        os.environ['MYSQL_PORT'] = config['port']
        os.environ['MYSQL_USER'] = config['user']
        os.environ['MYSQL_PASSWORD'] = config['password']
        os.environ['MYSQL_DATABASE'] = config['database']
        
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Create database
        if db_manager.create_database():
            print("✅ Database created")
        else:
            print("❌ Failed to create database")
            return False
        
        # Create tables
        if db_manager.create_all_tables():
            print("✅ Tables created")
        else:
            print("❌ Failed to create tables")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False

def create_sample_data():
    """Create sample data in MySQL"""
    print("\n📊 Creating Sample Data...")
    
    try:
        from sample_data_mysql import create_sample_data
        create_sample_data()
        print("✅ Sample data created")
        return True
    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False

def create_mysql_main():
    """Create main.py file configured for MySQL"""
    main_mysql = '''#!/usr/bin/env python3
"""
Hospital Appointment System with MySQL Database
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from api.whatsapp_controller_enhanced import router as whatsapp_router

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Hospital WhatsApp Bot - MySQL",
    description="WhatsApp appointment booking system with MySQL database",
    version="2.0.0-mysql"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(whatsapp_router, prefix="/api/whatsapp", tags=["whatsapp"])

@app.get("/")
async def root():
    return {
        "message": "Hospital WhatsApp Bot API - MySQL", 
        "version": "2.0.0-mysql",
        "database": "MySQL",
        "features": [
            "MySQL database integration",
            "Message logging",
            "Appointment booking via API",
            "Patient lookup",
            "Enhanced message processing"
        ]
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "MySQL hospital system is running", "database": "MySQL"}

@app.get("/status")
async def system_status():
    """Get system status with MySQL info"""
    try:
        from services.database_service_mysql import DatabaseService
        from models import Clinic, Doctor, Patient, Appointment
        
        db_service = DatabaseService()
        
        # Get basic counts
        db = db_service.db
        clinic_count = db.query(Clinic).count()
        doctor_count = db.query(Doctor).count()
        patient_count = db.query(Patient).count()
        appointment_count = db.query(Appointment).count()
        
        # Get upcoming appointments
        upcoming_count = len(db_service.get_upcoming_appointments_for_reminders(24))
        
        db_service.close()
        
        return {
            "status": "healthy",
            "version": "2.0.0-mysql",
            "database": {
                "type": "MySQL",
                "host": os.getenv("MYSQL_HOST", "localhost"),
                "database": os.getenv("MYSQL_DATABASE", "hospital_appointment_system"),
                "status": "connected"
            },
            "data": {
                "clinics": clinic_count,
                "doctors": doctor_count,
                "patients": patient_count,
                "appointments": appointment_count,
                "upcoming_appointments": upcoming_count
            },
            "features": {
                "message_logging": True,
                "database_integration": True,
                "appointment_booking": True,
                "patient_lookup": True,
                "reminder_system": True
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "database": {
                "type": "MySQL",
                "status": "disconnected"
            },
            "error": str(e)
        }

if __name__ == "__main__":
    print("🏥 Starting Hospital Appointment System with MySQL...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("📊 System Status: http://localhost:8000/status")
    print("🗄️ Database: MySQL")
    print("💾 Database Integration: ENABLED")
    print("📝 Message Logging: ENABLED")
    print("🛑 Press Ctrl+C to stop\\n")
    
    uvicorn.run("main_mysql:app", host="0.0.0.0", port=8000, reload=True)
'''
    
    with open('main_mysql.py', 'w', encoding='utf-8') as f:
        f.write(main_mysql)
    
    print("✅ Created main_mysql.py")

def main():
    """Main setup function"""
    print("🏥 Hospital Appointment System - MySQL Setup")
    print("=" * 50)
    
    # Install dependencies
    install_mysql_dependencies()
    
    # Create .env configuration
    config = create_env_file()
    
    # Test MySQL connection
    if not test_mysql_connection(config):
        print("\n❌ MySQL connection failed. Please check your configuration.")
        print("Make sure MySQL server is running and credentials are correct.")
        input("Press Enter to exit...")
        return
    
    # Setup database
    if not setup_database(config):
        print("\n❌ Database setup failed.")
        input("Press Enter to exit...")
        return
    
    # Create sample data
    create_sample_data()
    
    # Create MySQL main file
    create_mysql_main()
    
    print("\n🎉 MySQL Setup Complete!")
    print("\n📋 What's configured:")
    print("✅ MySQL database connection")
    print("✅ Database and tables created")
    print("✅ Sample data inserted")
    print("✅ Enhanced API with MySQL")
    print("✅ Environment configuration")
    
    print("\n🚀 To start the system:")
    print("1. python main_mysql.py")
    print("2. Visit: http://localhost:8000")
    print("3. Check: http://localhost:8000/status")
    
    print(f"\n🗄️ MySQL Database Info:")
    print(f"Host: {config['host']}:{config['port']}")
    print(f"Database: {config['database']}")
    print(f"User: {config['user']}")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()