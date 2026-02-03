#!/usr/bin/env python3
"""
MySQL Installation and Setup Guide for Windows
"""

import subprocess
import sys
import os
import webbrowser
from pathlib import Path

def check_mysql_installed():
    """Check if MySQL is installed"""
    print("🔍 Checking MySQL Installation...")
    
    # Check common MySQL installation paths
    mysql_paths = [
        r"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe",
        r"C:\Program Files\MySQL\MySQL Server 5.7\bin\mysql.exe",
        r"C:\Program Files (x86)\MySQL\MySQL Server 8.0\bin\mysql.exe",
        r"C:\Program Files (x86)\MySQL\MySQL Server 5.7\bin\mysql.exe",
        r"C:\xampp\mysql\bin\mysql.exe",
        r"C:\wamp64\bin\mysql\mysql8.0.31\bin\mysql.exe"
    ]
    
    for path in mysql_paths:
        if os.path.exists(path):
            print(f"✅ MySQL found at: {path}")
            return path
    
    # Check if mysql is in PATH
    try:
        result = subprocess.run(["mysql", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ MySQL found in system PATH")
            return "mysql"
    except:
        pass
    
    print("❌ MySQL not found")
    return None

def check_mysql_service():
    """Check if MySQL service is running"""
    print("\n🔍 Checking MySQL Service...")
    
    try:
        # Check MySQL service status
        result = subprocess.run(
            ["sc", "query", "MySQL80"], 
            capture_output=True, text=True, shell=True
        )
        
        if "RUNNING" in result.stdout:
            print("✅ MySQL service is running")
            return True
        elif "STOPPED" in result.stdout:
            print("⚠️ MySQL service is stopped")
            return False
        else:
            print("❌ MySQL service not found")
            return False
            
    except Exception as e:
        print(f"❌ Error checking MySQL service: {e}")
        return False

def start_mysql_service():
    """Start MySQL service"""
    print("\n🚀 Starting MySQL Service...")
    
    try:
        # Try to start MySQL80 service
        result = subprocess.run(
            ["net", "start", "MySQL80"], 
            capture_output=True, text=True, shell=True
        )
        
        if result.returncode == 0:
            print("✅ MySQL service started successfully")
            return True
        else:
            print(f"❌ Failed to start MySQL service: {result.stderr}")
            
            # Try alternative service names
            for service_name in ["MySQL", "MySQL57", "mysqld"]:
                try:
                    result = subprocess.run(
                        ["net", "start", service_name], 
                        capture_output=True, text=True, shell=True
                    )
                    if result.returncode == 0:
                        print(f"✅ MySQL service '{service_name}' started successfully")
                        return True
                except:
                    continue
            
            return False
            
    except Exception as e:
        print(f"❌ Error starting MySQL service: {e}")
        return False

def install_mysql_options():
    """Show MySQL installation options"""
    print("\n📦 MySQL Installation Options")
    print("=" * 35)
    
    print("Choose an installation method:")
    print("1. MySQL Installer (Recommended)")
    print("2. XAMPP (Includes MySQL + phpMyAdmin)")
    print("3. WAMP (Windows + Apache + MySQL + PHP)")
    print("4. Manual MySQL Download")
    print("5. Skip installation (I'll install manually)")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == "1":
        install_mysql_installer()
    elif choice == "2":
        install_xampp()
    elif choice == "3":
        install_wamp()
    elif choice == "4":
        manual_mysql_download()
    elif choice == "5":
        print("⚠️ Please install MySQL manually and run this script again")
    else:
        print("❌ Invalid choice")

def install_mysql_installer():
    """Guide for MySQL Installer"""
    print("\n📦 MySQL Installer Installation")
    print("=" * 35)
    
    print("1. Opening MySQL download page...")
    webbrowser.open("https://dev.mysql.com/downloads/installer/")
    
    print("\n📋 Installation Steps:")
    print("1. Download 'mysql-installer-web-community-8.x.x.msi'")
    print("2. Run the installer as Administrator")
    print("3. Choose 'Developer Default' setup")
    print("4. Set root password (remember this!)")
    print("5. Complete the installation")
    print("6. MySQL service will start automatically")
    
    input("\nPress Enter after installation is complete...")

def install_xampp():
    """Guide for XAMPP installation"""
    print("\n📦 XAMPP Installation")
    print("=" * 25)
    
    print("1. Opening XAMPP download page...")
    webbrowser.open("https://www.apachefriends.org/download.html")
    
    print("\n📋 Installation Steps:")
    print("1. Download XAMPP for Windows")
    print("2. Run installer as Administrator")
    print("3. Install to C:\\xampp")
    print("4. Start XAMPP Control Panel")
    print("5. Start MySQL service")
    print("6. Default MySQL user: root, password: (empty)")
    
    input("\nPress Enter after installation is complete...")

def install_wamp():
    """Guide for WAMP installation"""
    print("\n📦 WAMP Installation")
    print("=" * 22)
    
    print("1. Opening WAMP download page...")
    webbrowser.open("https://www.wampserver.com/en/")
    
    print("\n📋 Installation Steps:")
    print("1. Download WampServer")
    print("2. Run installer as Administrator")
    print("3. Start WampServer")
    print("4. MySQL will be available")
    print("5. Default MySQL user: root, password: (empty)")
    
    input("\nPress Enter after installation is complete...")

def manual_mysql_download():
    """Guide for manual MySQL download"""
    print("\n📦 Manual MySQL Download")
    print("=" * 30)
    
    print("1. Opening MySQL Community Server download...")
    webbrowser.open("https://dev.mysql.com/downloads/mysql/")
    
    print("\n📋 Installation Steps:")
    print("1. Download MySQL Community Server ZIP")
    print("2. Extract to C:\\mysql")
    print("3. Add C:\\mysql\\bin to system PATH")
    print("4. Run 'mysqld --initialize-insecure' as Administrator")
    print("5. Install service: 'mysqld --install'")
    print("6. Start service: 'net start mysql'")
    
    input("\nPress Enter after installation is complete...")

def create_simple_mysql_test():
    """Create a simple MySQL connection test"""
    test_script = '''#!/usr/bin/env python3
"""
Simple MySQL connection test
"""

import pymysql
import os

def test_connection():
    """Test MySQL connection with different configurations"""
    
    configs = [
        # Standard configuration
        {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "",
            "name": "Standard (no password)"
        },
        # XAMPP configuration
        {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "",
            "name": "XAMPP (default)"
        },
        # Custom password
        {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": input("Enter MySQL root password (or press Enter for no password): "),
            "name": "Custom password"
        }
    ]
    
    for config in configs:
        print(f"\\n🔍 Testing {config['name']}...")
        try:
            connection = pymysql.connect(
                host=config["host"],
                port=config["port"],
                user=config["user"],
                password=config["password"]
            )
            
            with connection.cursor() as cursor:
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()
                print(f"✅ Connected! MySQL version: {version[0]}")
                
                # Create database
                cursor.execute("CREATE DATABASE IF NOT EXISTS hospital_appointment_system")
                print("✅ Database 'hospital_appointment_system' created")
            
            connection.close()
            
            # Save working configuration
            env_content = f"""# MySQL Configuration (Working)
MYSQL_HOST={config["host"]}
MYSQL_PORT={config["port"]}
MYSQL_USER={config["user"]}
MYSQL_PASSWORD={config["password"]}
MYSQL_DATABASE=hospital_appointment_system
"""
            
            with open('.env', 'w') as f:
                f.write(env_content)
            
            print("✅ Configuration saved to .env file")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            continue
    
    return False

if __name__ == "__main__":
    print("🔍 MySQL Connection Test")
    print("=" * 25)
    
    if test_connection():
        print("\\n🎉 MySQL is working!")
        print("🚀 You can now run: python setup_mysql.py")
    else:
        print("\\n❌ All connection attempts failed")
        print("🔧 Please check MySQL installation and try again")
    
    input("\\nPress Enter to exit...")
'''
    
    with open('test_mysql_simple.py', 'w', encoding='utf-8') as f:
        f.write(test_script)
    
    print("✅ Created test_mysql_simple.py")

def main():
    """Main installation guide"""
    print("🏥 MySQL Installation Guide for Windows")
    print("=" * 45)
    
    # Check if MySQL is installed
    mysql_path = check_mysql_installed()
    
    if mysql_path:
        # MySQL is installed, check if service is running
        if check_mysql_service():
            print("\n✅ MySQL is installed and running!")
            print("🔧 The connection issue might be with credentials")
            
            # Create simple test
            create_simple_mysql_test()
            
            print("\n🧪 Run this test to check connection:")
            print("python test_mysql_simple.py")
            
        else:
            print("\n⚠️ MySQL is installed but not running")
            if start_mysql_service():
                print("✅ MySQL service started!")
                create_simple_mysql_test()
                print("\n🧪 Run this test: python test_mysql_simple.py")
            else:
                print("❌ Could not start MySQL service")
                print("🔧 Try starting it manually from Services or XAMPP Control Panel")
    else:
        # MySQL not installed
        print("\n❌ MySQL is not installed on your system")
        install_mysql_options()
    
    print("\n📋 Next Steps:")
    print("1. Ensure MySQL is installed and running")
    print("2. Run: python test_mysql_simple.py")
    print("3. If test passes, run: python setup_mysql.py")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()