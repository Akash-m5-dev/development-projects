#!/usr/bin/env python3
"""
Simple MySQL connection test
"""

import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def test_mysql_connection():
    """Test basic MySQL connection"""
    print("🔍 Testing Basic MySQL Connection")
    print("=" * 50)
    
    # Get credentials from .env
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "hospital_appointment_system")
    
    print(f"📋 Connection Details:")
    print(f"   Host: {host}")
    print(f"   Port: {port}")
    print(f"   User: {user}")
    print(f"   Password: {'*' * len(password) if password else 'EMPTY'}")
    print(f"   Database: {database}")
    
    try:
        # Test connection without database first
        print(f"\n1️⃣ Testing connection to MySQL server...")
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password
        )
        print("✅ MySQL server connection successful!")
        
        # Test if database exists
        print(f"\n2️⃣ Checking if database '{database}' exists...")
        cursor = connection.cursor()
        cursor.execute("SHOW DATABASES")
        databases = [db[0] for db in cursor.fetchall()]
        
        if database in databases:
            print(f"✅ Database '{database}' exists!")
        else:
            print(f"❌ Database '{database}' does not exist!")
            print(f"📋 Available databases: {databases}")
            
            # Create database
            print(f"\n3️⃣ Creating database '{database}'...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {database}")
            print(f"✅ Database '{database}' created!")
        
        # Test connection to specific database
        print(f"\n4️⃣ Testing connection to database '{database}'...")
        connection.close()
        
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        
        if result and result[0] == 1:
            print("✅ Database connection successful!")
            
            # Check tables
            print(f"\n5️⃣ Checking tables in database...")
            cursor.execute("SHOW TABLES")
            tables = [table[0] for table in cursor.fetchall()]
            
            if tables:
                print(f"✅ Found {len(tables)} tables: {tables}")
            else:
                print("❌ No tables found in database")
                print("💡 You may need to run: python setup_sample_data_for_queries.py")
            
            return True
        else:
            print("❌ Database query failed")
            return False
            
    except pymysql.Error as e:
        print(f"❌ MySQL Error: {e}")
        
        if "Access denied" in str(e):
            print("\n💡 Access denied solutions:")
            print("1. Check if MySQL password is correct")
            print("2. Try connecting without password (if MySQL has no password)")
            print("3. Reset MySQL root password")
            
        elif "Can't connect" in str(e):
            print("\n💡 Connection failed solutions:")
            print("1. Check if MySQL service is running")
            print("2. Start MySQL service: net start mysql")
            print("3. Check if port 3306 is correct")
            
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    finally:
        try:
            if 'connection' in locals():
                connection.close()
        except:
            pass

if __name__ == "__main__":
    print("🏥 Hospital Database - Simple MySQL Test")
    print("=" * 50)
    
    success = test_mysql_connection()
    
    if success:
        print("\n🎉 MySQL connection working!")
        print("✅ Your WhatsApp bot should now be able to fetch doctors data")
    else:
        print("\n❌ MySQL connection failed")
        print("🔧 Please fix the database connection first")
        
    print("\n💡 Next steps:")
    print("1. If connection works: python services/whatsapp_selenium_db_integrated.py")
    print("2. If connection fails: Check MySQL service and credentials")