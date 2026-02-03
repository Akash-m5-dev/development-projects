#!/usr/bin/env python3
"""
Test script to verify installation
"""

def test_imports():
    """Test if all required packages can be imported"""
    print("🧪 Testing package imports...")
    
    try:
        import fastapi
        print("✅ FastAPI imported successfully")
    except ImportError as e:
        print(f"❌ FastAPI import failed: {e}")
        return False
    
    try:
        import uvicorn
        print("✅ Uvicorn imported successfully")
    except ImportError as e:
        print(f"❌ Uvicorn import failed: {e}")
        return False
    
    try:
        import sqlalchemy
        print("✅ SQLAlchemy imported successfully")
    except ImportError as e:
        print(f"❌ SQLAlchemy import failed: {e}")
        return False
    
    try:
        import selenium
        print("✅ Selenium imported successfully")
    except ImportError as e:
        print(f"❌ Selenium import failed: {e}")
        return False
    
    try:
        import apscheduler
        print("✅ APScheduler imported successfully")
    except ImportError as e:
        print(f"❌ APScheduler import failed: {e}")
        return False
    
    try:
        import requests
        print("✅ Requests imported successfully")
    except ImportError as e:
        print(f"❌ Requests import failed: {e}")
        return False
    
    return True

def test_database():
    """Test database creation"""
    print("\n🗄️ Testing database...")
    
    try:
        from database import create_tables, get_db_session
        create_tables()
        
        db = get_db_session()
        db.close()
        
        print("✅ Database connection successful")
        return True
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_models():
    """Test model imports"""
    print("\n📊 Testing models...")
    
    try:
        from models import Clinic, Doctor, Patient, Appointment
        print("✅ All models imported successfully")
        return True
    except Exception as e:
        print(f"❌ Model import failed: {e}")
        return False

def test_services():
    """Test service imports"""
    print("\n🔧 Testing services...")
    
    try:
        from services.database_service import DatabaseService
        print("✅ Database service imported successfully")
    except Exception as e:
        print(f"❌ Database service import failed: {e}")
        return False
    
    try:
        from services.whatsapp_selenium import WhatsAppSelenium
        print("✅ WhatsApp service imported successfully")
    except Exception as e:
        print(f"❌ WhatsApp service import failed: {e}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🏥 Hospital Appointment System - Installation Test")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test database
    if not test_database():
        all_passed = False
    
    # Test models
    if not test_models():
        all_passed = False
    
    # Test services
    if not test_services():
        all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Installation is successful.")
        print("\n📋 Next steps:")
        print("1. Run: python main.py (API server)")
        print("2. Run: python run_reminder_scheduler.py (Scheduler)")
        print("3. Visit: http://localhost:8000/health")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\n🔧 Try:")
        print("1. pip install -r requirements_minimal.txt")
        print("2. python setup_windows.py")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()