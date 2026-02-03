#!/usr/bin/env python3
"""
Ultra-simple setup that works on any Windows system
"""

import subprocess
import sys
import os

def install_simple():
    """Install only essential packages"""
    print("Installing essential packages only...")
    
    packages = [
        "fastapi==0.68.0",
        "uvicorn==0.15.0", 
        "sqlalchemy==1.4.23",
        "selenium==4.15.2",
        "webdriver-manager==4.0.1",
        "apscheduler==3.10.4",
        "requests==2.31.0"
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", package], 
                         check=True, capture_output=True)
            print(f"OK: {package} installed")
        except:
            print(f"WARNING: {package} failed, trying without version...")
            pkg_name = package.split("==")[0]
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pkg_name], 
                             check=True, capture_output=True)
                print(f"OK: {pkg_name} installed")
            except:
                print(f"ERROR: {pkg_name} failed")

def setup_database():
    """Setup database"""
    print("\nSetting up database...")
    try:
        from database import create_tables
        create_tables()
        print("OK: Database tables created")
        
        from sample_data import create_sample_data
        create_sample_data()
        print("OK: Sample data created")
    except Exception as e:
        print(f"ERROR: Database setup failed: {e}")

def create_simple_runner():
    """Create simple Python runner"""
    runner_code = '''#!/usr/bin/env python3
"""Simple runner for the hospital system"""

import subprocess
import sys

def run_api():
    print("Starting API server...")
    print("Visit: http://localhost:8000")
    subprocess.run([sys.executable, "main_simple.py"])

def run_scheduler():
    print("Starting reminder scheduler...")
    print("Scan WhatsApp QR code when prompted")
    subprocess.run([sys.executable, "run_reminder_scheduler.py"])

if __name__ == "__main__":
    if len(sys.argv) > 1:
        if sys.argv[1] == "api":
            run_api()
        elif sys.argv[1] == "scheduler":
            run_scheduler()
        else:
            print("Usage: python simple_run.py [api|scheduler]")
    else:
        print("Hospital System Runner")
        print("Commands:")
        print("  python simple_run.py api       - Start API server")
        print("  python simple_run.py scheduler - Start reminder scheduler")
'''
    
    with open('simple_run.py', 'w', encoding='utf-8') as f:
        f.write(runner_code)
    print("Created simple_run.py")

def main():
    print("Hospital Ultra-Simple Setup")
    print("=" * 40)
    
    # Install packages
    install_simple()
    
    # Setup database
    setup_database()
    
    # Create runner
    create_simple_runner()
    
    print("\nSetup complete!")
    print("\nTo run:")
    print("1. API Server:    python simple_run.py api")
    print("2. Scheduler:     python simple_run.py scheduler")
    print("3. Or manually:   python main_simple.py")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()