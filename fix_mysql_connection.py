#!/usr/bin/env python3
"""
Fix MySQL connection issues
"""

import os
from dotenv import load_dotenv

def fix_env_file():
    """Fix the .env file format"""
    print("🔧 Fixing .env file...")
    
    if os.path.exists('.env'):
        with open('.env', 'r') as f:
            content = f.read()
        
        print("Current .env content:")
        print(content)
        print()
        
        # Check for issues
        if '2000@localhost' in content:
            print("❌ Found malformed connection string")
            
            # Fix the connection string
            fixed_content = content.replace('2000@localhost', 'localhost')
            
            with open('.env', 'w') as f:
                f.write(fixed_content)
            
            print("✅ Fixed .env file")
        
        # Reload environment
        load_dotenv()
        
        print("📋 Current MySQL Configuration:")
        print(f"Host: {os.getenv('MYSQL_HOST', 'localhost')}")
        print(f"Port: {os.getenv('MYSQL_PORT', '3306')}")
        print(f"User: {os.getenv('MYSQL_USER', 'root')}")
        print(f"Database: {os.getenv('MYSQL_DATABASE', 'HAS')}")
        print()

def create_correct_env():
    """Create a correct .env file"""
    print("📝 Creating correct .env file...")
    
    env_content = """# Hospital Appointment System - MySQL Configuration

# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=hospital_appointment_system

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
    
    print("✅ Created correct .env file")

def test_mysql_manually():
    """Test MySQL connection manually"""
    print("🧪 Testing MySQL Connection...")
    
    try:
        import pymysql
        
        # Test with empty password (common for local development)
        connection = pymysql.connect(
            host='localhost',
            port=3306,
            user='root',
            password=''
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"✅ MySQL Connected! Version: {version[0]}")
            
            # Try to create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS hospital_appointment_system")
            print("✅ Database created/verified")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        
        # Try with common passwords
        common_passwords = ['', 'root', 'password', '123456']
        
        for pwd in common_passwords:
            try:
                print(f"🔍 Trying password: {'(empty)' if pwd == '' else pwd}")
                connection = pymysql.connect(
                    host='localhost',
                    port=3306,
                    user='root',
                    password=pwd
                )
                
                print(f"✅ Connected with password: {'(empty)' if pwd == '' else pwd}")
                
                # Update .env with working password
                load_dotenv()
                env_content = f"""# Hospital Appointment System - MySQL Configuration

# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD={pwd}
MYSQL_DATABASE=hospital_appointment_system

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
                
                print("✅ Updated .env with working password")
                connection.close()
                return True
                
            except:
                continue
        
        return False

def main():
    """Main fix function"""
    print("🔧 MySQL Connection Fix")
    print("=" * 25)
    
    # Fix .env file
    fix_env_file()
    
    # Test connection
    if test_mysql_manually():
        print("\n🎉 MySQL connection fixed!")
        print("🚀 You can now run: python setup_mysql.py")
    else:
        print("\n❌ MySQL connection still failing")
        print("\n🔧 Possible solutions:")
        print("1. Install MySQL: python install_mysql_windows.py")
        print("2. Start MySQL service: net start MySQL80")
        print("3. Check if XAMPP/WAMP MySQL is running")
        print("4. Verify MySQL root password")
        
        print("\n📋 Quick MySQL Installation Options:")
        print("• XAMPP: https://www.apachefriends.org/")
        print("• MySQL Installer: https://dev.mysql.com/downloads/installer/")
        print("• WAMP: https://www.wampserver.com/")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()