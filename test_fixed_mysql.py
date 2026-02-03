#!/usr/bin/env python3
"""
Test the fixed MySQL connection with URL encoding
"""

import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

def test_fixed_connection():
    """Test the fixed MySQL connection"""
    print("🔧 Testing Fixed MySQL Connection")
    print("=" * 35)
    
    # Load environment variables
    load_dotenv()
    
    # Your credentials
    host = "127.0.0.1"
    port = "3306"
    user = "root"
    password = "Balu@2000"
    database = "hospital_appointment_system"
    
    print("📋 Connection Details:")
    print(f"Host: {host}")
    print(f"Port: {port}")
    print(f"User: {user}")
    print(f"Password: {'*' * len(password)}")
    print(f"Database: {database}")
    
    # Show the URL encoding fix
    encoded_password = quote_plus(password)
    print(f"\n🔧 URL Encoding Fix:")
    print(f"Original password: {password}")
    print(f"URL encoded: {encoded_password}")
    
    connection_url = f"mysql+pymysql://{user}:{encoded_password}@{host}:{port}/{database}"
    print(f"Connection URL: mysql+pymysql://{user}:{encoded_password}@{host}:{port}/{database}")
    
    try:
        print("\n🧪 Testing SQLAlchemy with fixed URL...")
        from database_mysql import DatabaseManager
        
        db_manager = DatabaseManager()
        
        # Test connection
        if db_manager.test_connection():
            print("✅ SQLAlchemy connection successful!")
            
            # Test database operations
            if db_manager.create_database():
                print("✅ Database creation successful")
            
            if db_manager.create_all_tables():
                print("✅ Table creation successful")
            
            return True
        else:
            print("❌ SQLAlchemy connection still failing")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_sample_data():
    """Test creating sample data"""
    print("\n📊 Testing Sample Data Creation...")
    
    try:
        from sample_data_mysql import create_sample_data
        create_sample_data()
        print("✅ Sample data created successfully")
        return True
    except Exception as e:
        print(f"❌ Sample data error: {e}")
        return False

def main():
    """Main test function"""
    print("🏥 Fixed MySQL Connection Test")
    print("=" * 35)
    
    if test_fixed_connection():
        print("\n🎉 MySQL connection fixed!")
        
        # Test sample data
        if test_sample_data():
            print("\n✅ Everything is working!")
            print("\n🚀 You can now run:")
            print("1. python main_mysql_ready.py")
            print("2. Visit: http://localhost:8000")
            print("3. Check: http://localhost:8000/status")
        else:
            print("\n⚠️ Connection works but sample data has issues")
    else:
        print("\n❌ Connection still failing")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()