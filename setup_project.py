#!/usr/bin/env python3
"""
Project Setup Script
Sets up the hospital appointment booking system with all dependencies
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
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

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing Python dependencies...")
    
    # Upgrade pip first
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installing requirements"):
        return False
    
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
        
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=options)
        driver.quit()
        print("✅ Chrome and ChromeDriver are working")
        return True
    except Exception as e:
        print(f"⚠️ Chrome/ChromeDriver issue: {e}")
        print("📝 Please install Chrome browser and ensure ChromeDriver is in PATH")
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

def main():
    """Main setup function"""
    print("🏥 Hospital Appointment Booking System Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        print("❌ Failed to setup database")
        sys.exit(1)
    
    # Check Chrome/ChromeDriver
    check_chrome_driver()
    
    # Create environment file
    create_env_file()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. Run the main API server:")
    print("   python main.py")
    print("\n2. Run the appointment reminder scheduler:")
    print("   python run_reminder_scheduler.py")
    print("\n3. For WhatsApp integration:")
    print("   - Make sure Chrome browser is installed")
    print("   - Scan QR code when prompted")
    print("   - Keep the browser window open")
    print("\n4. API will be available at: http://localhost:8000")
    print("   - Health check: http://localhost:8000/health")
    print("   - API docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main()