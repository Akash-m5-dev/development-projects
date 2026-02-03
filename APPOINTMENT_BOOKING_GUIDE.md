# 📋 WhatsApp Appointment Booking Guide

## ✅ Status: WORKING
The appointment booking functionality has been successfully implemented and tested.

## 🚀 How to Run

### 1. Start the WhatsApp Bot
```bash
python services/whatsapp_selenium_db_integrated.py
```

### 2. Setup WhatsApp
- Scan the QR code with your phone
- Open any chat (or create a test chat with yourself)
- Press Enter when ready

### 3. Test Appointment Booking
Type any of these phrases to start booking:
- `book appointment`
- `schedule appointment` 
- `need appointment`
- `make appointment`
- `see doctor`
- `consultation`
- `checkup`

## 📝 Booking Flow (6 Steps)

### Step 1: Patient Name
- **New patients**: Enter your full name
- **Existing patients**: Automatically detected by phone number

### Step 2: Doctor Selection
Choose a doctor by:
- Doctor's name: `Dr. Smith`
- Specialty: `cardiologist`
- Show all: `show doctors`
- Number from list: `1`, `2`, `3`

### Step 3: Date Selection
Enter date as:
- `today` or `tomorrow`
- Day of week: `monday`, `tuesday`
- Date format: `25/01/2026`

### Step 4: Time Selection
Enter time as:
- `10:00 AM`, `2:30 PM`
- `10 AM`, `2 PM`
- `morning`, `afternoon`, `evening`

### Step 5: Reason/Symptoms
Describe briefly:
- `chest pain`
- `routine checkup`
- `follow-up visit`

### Step 6: Confirmation
- Type `CONFIRM` to book
- Type `CANCEL` to cancel
- Type `EDIT` to make changes

## 🎉 Success Response
After booking, you'll receive:
- Appointment confirmation ID
- Doctor details
- Date and time
- Fee amount
- Next steps instructions

## 🔧 Database Fixes Applied

### ✅ Patient Creation Fixed
- Added required `date_of_birth` field (default: 1990-01-01)
- Added required `gender` field (default: OTHER)
- Added optional `blood_group` and `address` fields

### ✅ Appointment Creation Fixed
- Combined `appointment_date` and `appointment_time` into single datetime field
- Added default `fee_amount` and `duration_minutes`
- Proper time parsing (AM/PM format)

### ✅ Enhanced Booking Triggers
Added more natural phrases to start booking:
- "see doctor", "consultation", "checkup"
- "make appointment", "get appointment"

## 📱 Other Available Commands

### Database Queries
- `show all doctors` - List all doctors
- `list clinics` - Show departments/clinics  
- `show patients` - Patient list (staff use)
- `my appointments` - Your upcoming appointments

### Doctor Search
- `cardiologist` - Find heart doctors
- `orthopedic` - Find bone doctors
- `pediatric` - Find child doctors
- `search Dr. Smith` - Find specific doctor

### General Info
- `hello` - Greeting and help
- `hours` - Hospital hours
- `location` - Hospital address
- `emergency` - Emergency contact

## 🧪 Testing
Run the test suite to verify everything works:
```bash
python test_appointment_booking_fixed.py
```

## 📞 Support
For any issues, patients can call: **(555) 123-4567**

---
*Last updated: January 25, 2026*