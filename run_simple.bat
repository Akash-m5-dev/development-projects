@echo off
echo 🏥 Hospital Appointment System - Simple Setup
echo ============================================
echo.

echo 📦 Installing packages...
python quick_setup.py

echo.
echo 🚀 Starting API server...
echo Visit: http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Health: http://localhost:8000/health
echo.
echo Press Ctrl+C to stop
echo.

python main_simple.py
pause