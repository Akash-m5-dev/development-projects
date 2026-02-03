#!/usr/bin/env python3
"""
Windows-specific setup script for Hospital Appointment System
Handles common Windows installation issues
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description, ignore_errors=False):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        if ignore_errors:
            print(f"⚠️ {description} had issues but continuing: {e.stderr}")
            return True
        else:
            print(f"❌ {description} failed: {e.stderr}")
            return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_dependencies_windows():
    """Install Python dependencies with Windows-specific handling"""
    print("📦 Installing Python dependencies for Windows...")
    
    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install wheel for better compatibility
    run_command(f"{sys.executable} -m pip install wheel", "Installing wheel", ignore_errors=True)
    
    # Try installing with pre-compiled wheels first
    print("🔄 Installing dependencies with pre-compiled wheels...")
    
    # Install core dependencies one by one to handle issues better
    core_deps = [
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0", 
        "pydantic==1.10.13",
        "sqlalchemy==2.0.23",
        "selenium==4.15.2",
        "webdriver-manager==4.0.1",
        "apscheduler==3.10.4",
        "requests==2.31.0",
        "httpx==0.25.2",
        "aiohttp==3.9.1",
        "python-multipart==0.0.6",
        "alembic==1.13.1"
    ]
    
    failed_packages = []
    
    for package in core_deps:
        print(f"Installing {package}...")
        if not run_command(f"{sys.executable} -m pip install {package}", f"Installing {package}", ignore_errors=True):
            failed_packages.append(package)
    
    if failed_packages:
        print(f"⚠️ Some packages failed to install: {failed_packages}")
        print("🔄 Trying alternative installation method...")
        
        # Try installing from requirements.txt with no-deps and then install deps
        run_command(f"{sys.executable} -m pip install --no-deps -r requirements.txt", "Installing without dependencies", ignore_errors=True)
    
    return True

def setup_database():
    """Setup database and create sample data"""
    print("🗄️ Setting up database...")
    
    try:
        # Import and run database setup
        from database import create_tables
        from sample_data import create_sample_data
        
        print("Creating database tables...")
        create_tables()
        print("✅ Database tables created")
        
        print("Creating sample data...")
        create_sample_data()
        print("✅ Sample data created")
        
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def check_chrome_driver():
    """Check if Chrome and ChromeDriver are available"""
    print("🌐 Checking Chrome/ChromeDriver...")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Use webdriver-manager to handle ChromeDriver automatically
        driver = webdriver.Chrome(ChromeDriverManager().install(), options=options)
        driver.quit()
        print("✅ Chrome and ChromeDriver are working")
        return True
    except Exception as e:
        print(f"⚠️ Chrome/ChromeDriver issue: {e}")
        print("📝 Please install Chrome browser")
        print("📝 ChromeDriver will be managed automatically")
        return False

def create_env_file():
    """Create environment configuration file"""
    env_content = """# Hospital Appointment System Configuration

# Database Configuration
DATABASE_URL=sqlite:///./hospital.db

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
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ Created .env configuration file")
    else:
        print("ℹ️ .env file already exists")

def create_run_batch_files():
    """Create Windows batch files for easy running"""
    
    # API Server batch file
    api_batch = """@echo off
echo Starting Hospital API Server...
echo Server will be available at: http://localhost:8000
echo API Documentation: http://localhost:8000/docs
echo Press Ctrl+C to stop
echo.
python main.py
pause
"""
    
    with open('run_api.bat', 'w') as f:
        f.write(api_batch)
    
    # Reminder Scheduler batch file
    scheduler_batch = """@echo off
echo Starting Appointment Reminder Scheduler...
echo Make sure to scan WhatsApp QR code when prompted
echo Scheduler will check every minute for appointments
echo Press Ctrl+C to stop
echo.
python run_reminder_scheduler.py
pause
"""
    
    with open('run_scheduler.bat', 'w') as f:
        f.write(scheduler_batch)
    
    # Setup database batch file
    setup_batch = """@echo off
echo Setting up database with sample data...
python sample_data.py
echo.
echo Database setup completed!
pause
"""
    
    with open('setup_database.bat', 'w') as f:
        f.write(setup_batch)
    
    print("✅ Created Windows batch files:")
    print("   - run_api.bat (Start API server)")
    print("   - run_scheduler.bat (Start reminder scheduler)")
    print("   - setup_database.bat (Setup database)")

def main():
    """Main setup function"""
    print("🏥 Hospital Appointment Booking System - Windows Setup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies_windows():
        print("❌ Failed to install some dependencies")
        print("🔄 You can try running the system anyway")
    
    # Setup database
    if not setup_database():
        print("❌ Failed to setup database")
        print("🔄 You can try running 'python sample_data.py' manually later")
    
    # Check Chrome/ChromeDriver
    check_chrome_driver()
    
    # Create environment file
    create_env_file()
    
    # Create Windows batch files
    create_run_batch_files()
    
    print("\n🎉 Windows setup completed!")
    print("\n📋 Next Steps:")
    print("1. Double-click 'run_api.bat' to start the API server")
    print("2. Double-click 'run_scheduler.bat' to start the reminder scheduler")
    print("3. Or use Python commands:")
    print("   python main.py")
    print("   python run_reminder_scheduler.py")
    print("\n4. API will be available at: http://localhost:8000")
    print("   - Health check: http://localhost:8000/health")
    print("   - API docs: http://localhost:8000/docs")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()