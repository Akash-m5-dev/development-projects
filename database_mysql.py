from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models.base import Base
from models import Clinic, Doctor, Patient, Appointment
import os
from typing import Generator

# MySQL Database Configuration
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")  # Changed from localhost to 127.0.0.1
MYSQL_PORT = os.getenv("MYSQL_PORT", "3306")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "hospital_appointment_system")

# MySQL Connection URL with URL encoding for special characters
from urllib.parse import quote_plus

# URL encode the password to handle special characters like @
encoded_password = quote_plus(MYSQL_PASSWORD)
DATABASE_URL = f"mysql+pymysql://{MYSQL_USER}:{encoded_password}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"

# Create engine with MySQL-specific settings
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    pool_pre_ping=True,
    pool_recycle=300,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Create database connection without specifying database
        temp_url = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}"
        temp_engine = create_engine(temp_url)
        
        with temp_engine.connect() as connection:
            connection.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}")
            print(f"✅ Database '{MYSQL_DATABASE}' created or already exists")
        
        temp_engine.dispose()
        return True
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

def create_tables():
    """Create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ All tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def test_connection():
    """Test database connection"""
    try:
        with engine.connect() as connection:
            result = connection.execute("SELECT 1")
            print("✅ MySQL connection successful")
            return True
    except Exception as e:
        print(f"❌ MySQL connection failed: {e}")
        return False

def get_db() -> Generator[Session, None, None]:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session() -> Session:
    """Get database session"""
    return SessionLocal()

class DatabaseManager:
    def __init__(self):
        self.engine = engine
        self.SessionLocal = SessionLocal
    
    def create_database(self):
        """Create database"""
        return create_database()
    
    def create_all_tables(self):
        """Create all tables"""
        return create_tables()
    
    def test_connection(self):
        """Test connection"""
        return test_connection()
    
    def drop_all_tables(self):
        """Drop all tables"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            print("✅ All tables dropped")
            return True
        except Exception as e:
            print(f"❌ Error dropping tables: {e}")
            return False
    
    def get_session(self) -> Session:
        return self.SessionLocal()
    
    def close_session(self, session: Session):
        session.close()

# Global database manager instance
db_manager = DatabaseManager()