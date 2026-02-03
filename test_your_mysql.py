#!/usr/bin/env python3
"""
Test MySQL connection with your specific credentials
"""

import pymysql
import os
from dotenv import load_dotenv

def test_mysql_connection():
    """Test MySQL connection with your credentials"""
    print("🔍 Testing MySQL Connection with Your Credentials")
    print("=" * 50)
    
    # Load environment variables
    load_dotenv()
    
    # Your MySQL credentials
    config = {
        "host": "127.0.0.1",
        "port": 3306,
        "user": "root",
        "password": "Balu@2000",
        "database": "hospital_appointment_system"
    }
    
    print("📋 MySQL Configuration:")
    print(f"Host: {config['host']}")
    print(f"Port: {config['port']}")
    print(f"User: {config['user']}")
    print(f"Password: {'*' * len(config['password'])}")
    print(f"Database: {config['database']}")
    print()
    
    try:
        # Test connection without database first
        print("🔍 Testing connection to MySQL server...")
        connection = pymysql.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"]
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"✅ Connected to MySQL! Version: {version[0]}")
            
            # Create database if it doesn't exist
            print(f"🗄️ Creating database '{config['database']}'...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config['database']}")
            print(f"✅ Database '{config['database']}' created/verified")
            
            # Show existing databases
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print(f"📊 Available databases: {[db[0] for db in databases]}")
        
        connection.close()
        
        # Test connection with database
        print(f"\n🔍 Testing connection to database '{config['database']}'...")
        connection = pymysql.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"],
            database=config["database"]
        )
        
        with connection.cursor() as cursor:
            cursor.execute("SELECT DATABASE()")
            current_db = cursor.fetchone()
            print(f"✅ Connected to database: {current_db[0]}")
        
        connection.close()
        
        print("\n🎉 MySQL connection successful!")
        return True
        
    except Exception as e:
        print(f"❌ MySQL connection failed: {e}")
        
        # Common troubleshooting
        print("\n🔧 Troubleshooting:")
        if "Access denied" in str(e):
            print("• Check username and password")
            print("• Verify user has proper privileges")
        elif "Can't connect" in str(e):
            print("• Check if MySQL server is running")
            print("• Verify host and port (127.0.0.1:3306)")
            print("• Check firewall settings")
        elif "Unknown database" in str(e):
            print("• Database will be created automatically")
        
        return False

def test_sqlalchemy_connection():
    """Test SQLAlchemy connection"""
    print("\n🧪 Testing SQLAlchemy Connection...")
    
    try:
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        if db_manager.test_connection():
            print("✅ SQLAlchemy connection successful")
            
            # Test database creation
            if db_manager.create_database():
                print("✅ Database creation successful")
            
            # Test table creation
            if db_manager.create_all_tables():
                print("✅ Table creation successful")
            
            return True
        else:
            print("❌ SQLAlchemy connection failed")
            return False
            
    except Exception as e:
        print(f"❌ SQLAlchemy error: {e}")
        return False

def main():
    """Main test function"""
    print("🏥 MySQL Connection Test with Your Credentials")
    print("=" * 55)
    
    # Test basic MySQL connection
    if test_mysql_connection():
        print("\n" + "="*50)
        
        # Test SQLAlchemy connection
        if test_sqlalchemy_connection():
            print("\n🎉 All tests passed!")
            print("🚀 You can now run: python setup_mysql.py")
            print("🚀 Or directly run: python sample_data_mysql.py")
        else:
            print("\n⚠️ Basic connection works but SQLAlchemy has issues")
    else:
        print("\n❌ Basic MySQL connection failed")
        print("🔧 Please check MySQL server status and credentials")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()