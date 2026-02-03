#!/usr/bin/env python3
"""
Update database with MessageLog table
"""

from database import db_manager
from models import MessageLog

if __name__ == "__main__":
    print("Updating database with MessageLog table...")
    
    try:
        # Create the new table
        db_manager.create_all_tables()
        print("✅ Database updated successfully!")
        print("MessageLog table created.")
        
    except Exception as e:
        print(f"❌ Error updating database: {e}")