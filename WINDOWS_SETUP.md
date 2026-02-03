# Windows Setup Guide

## 🚨 Quick Fix for Rust/Pydantic Error

If you're getting Rust compilation errors, use this simple approach:

### Option 1: Use Minimal Requirements (Recommended)
```cmd
pip install -r requirements_minimal.txt
```

### Option 2: Use Windows Setup Script
```cmd
python setup_windows.py
```

### Option 3: Manual Installation
```cmd
# Install core packages individually
pip install fastapi==0.95.2
pip install uvicorn==0.22.0
pip install sqlalchemy==1.4.48
pip install selenium==4.15.2
pip install webdriver-manager==4.0.1
pip install apscheduler==3.10.4
pip install requests==2.31.0
```

## 🏃‍♂️ Running the System

### Easy Way (Double-click batch files):
1. **run_api.bat** - Start API server
2. **run_scheduler.bat** - Start reminder scheduler
3. **setup_database.bat** - Setup database

### Command Line Way:
```cmd
# Setup database
python sample_data.py

# Run API server
python main.py

# Run reminder scheduler (in another terminal)
python run_reminder_scheduler.py
```

## 📱 WhatsApp Setup

1. Run the scheduler: `python run_reminder_scheduler.py`
2. Chrome browser will open
3. Scan QR code with your WhatsApp mobile app
4. Keep browser window open
5. System will send reminders automatically

## 🔧 Troubleshooting

### Chrome Issues
- Install Google Chrome browser
- ChromeDriver is managed automatically

### Port Issues
```cmd
# If port 8000 is busy, kill the process
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

### Database Issues
```cmd
# Recreate database
del hospital.db
python sample_data.py
```

## ✅ Verify Installation

```cmd
# Check if everything works
python -c "import fastapi, sqlalchemy, selenium, apscheduler; print('All packages installed successfully!')"

# Test database
python sample_data.py

# Test API
python main.py
# Then visit: http://localhost:8000/health
```

## 🎯 What You Get

- **API Server**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Sample Data**: 1 clinic, 3 doctors, 3 patients, 10 appointments
- **WhatsApp Bot**: Automated responses and reminders
- **Scheduler**: Checks every minute for upcoming appointments

The system is designed to work out-of-the-box on Windows with minimal setup!