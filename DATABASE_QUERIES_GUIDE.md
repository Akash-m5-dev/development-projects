# 🏥 Hospital WhatsApp Bot - Database Query Guide

## 📋 Overview

Your WhatsApp bot now supports database queries! Users can ask for information directly from your hospital database and get formatted responses with doctor details, appointments, clinics, and more.

## 🚀 Quick Setup

### 1. Setup Sample Data
```bash
python setup_sample_data_for_queries.py
```

### 2. Test Database Queries
```bash
python test_database_queries.py
```

### 3. Run Your Bot
```bash
# Terminal 1: Main API
python main.py

# Terminal 2: Reminder Scheduler
python run_reminder_scheduler.py
```

## 💬 Supported WhatsApp Queries

### 👨‍⚕️ Doctor Queries

**Show All Doctors:**
- `show all doctors`
- `list doctors`
- `doctors list`
- `available doctors`
- `saare doctors batao`

**Specialty-Specific Doctors:**
- `cardiology doctors` / `heart doctors`
- `orthopedic doctors` / `bone doctors`
- `pediatric doctors` / `child doctors`
- `dermatology doctors` / `skin doctors`
- `neurology doctors` / `brain doctors`
- `gynecology doctors` / `lady doctors`

**Search Doctors:**
- `search doctor smith`
- `find dr. patel`
- `dr. sharma ko dhundo`

### 📅 Appointment Queries

**Show Appointments:**
- `show appointments`
- `my appointments`
- `list appointments`
- `check appointments`

**Patient-Specific:**
- `my next appointment`
- `upcoming appointments`
- `appointment history`

### 🏥 Hospital Information

**Clinics/Departments:**
- `show clinics`
- `list departments`
- `all clinics`
- `hospital departments`

**Patients (Staff Use):**
- `show patients`
- `list patients`
- `patient list`

## 📱 Example Conversations

### Example 1: Show All Doctors
```
User: show all doctors
Bot: 👨‍⚕️ **All Available Doctors:**

1. **Dr. Rajesh Sharma**
   🎓 Cardiology
   💰 Fee: ₹1000
   📞 555-1001

2. **Dr. Priya Patel**
   🎓 Orthopedics
   💰 Fee: ₹800
   📞 555-1002

💡 **To book:** Call (555) 123-4567 or say 'book appointment'
```

### Example 2: Specialty Doctors
```
User: cardiology doctors
Bot: 🏥 **Cardiology Doctors:**

1. **Dr. Rajesh Sharma**
   💰 Fee: ₹1000
   📞 555-1001
   🏥 Cardiology Department

2. **Dr. Neha Agarwal**
   💰 Fee: ₹900
   📞 555-1006
   🏥 Cardiology Department

💡 **To book:** Call (555) 123-4567
```

### Example 3: Patient Appointments
```
User: my appointments
Bot: 📋 **Your Appointments (Rahul):**

1. ✅ **SCHEDULED**
   👨‍⚕️ Dr. Rajesh Sharma
   📅 26/01/2026 at 10:00 AM

2. 📅 **SCHEDULED**
   👨‍⚕️ Dr. Priya Patel
   📅 28/01/2026 at 02:00 PM
```

## 🔧 Technical Implementation

### New NLU Intents Added:
- `show_doctors`
- `show_appointments`
- `show_patients`
- `show_clinics`
- `search_doctor`
- `get_doctor_schedule`

### New Actions Added:
- `action_show_doctors`
- `action_show_appointments`
- `action_show_patients`
- `action_show_clinics`
- `action_search_doctor`
- `action_get_doctor_schedule`

### Database Service Methods:
- `get_all_doctors()`
- `get_doctors_by_specialty()`
- `search_doctors_by_name()`
- `get_all_patients()`
- `get_all_clinics()`
- `get_patient_appointments()`
- `get_recent_appointments()`

## 🎯 Features

### ✅ What's Working:
- **Real-time database queries** from WhatsApp
- **Formatted responses** with emojis and structure
- **Specialty filtering** (cardiology, orthopedics, etc.)
- **Patient-specific data** (when phone number matches)
- **Multi-language support** (English + Hindi)
- **Error handling** with fallback messages

### 🔄 Response Format:
- **Structured data** with clear sections
- **Emojis** for visual appeal
- **Contact information** for follow-up
- **Action suggestions** (book appointment, call)
- **Limited results** (max 10 items) for readability

## 🛠️ Customization

### Add New Query Types:
1. **Add intent** to `nlu.yml`
2. **Create action** in `actions.py`
3. **Add rule** to `rules.yml`
4. **Update domain** in `domain.yml`

### Modify Response Format:
Edit the response generation in:
- `actions.py` (Rasa actions)
- `whatsapp_selenium_working.py` (WhatsApp bot)

### Add New Specialties:
Update the specialty mapping in:
```python
# services/database_service_mysql.py
specialty_mapping = {
    'your_specialty': SpecialtyEnum.YOUR_SPECIALTY,
    # ... existing mappings
}
```

## 🔍 Testing

### Manual Testing:
1. Send WhatsApp messages with queries
2. Check database responses
3. Verify formatting and data accuracy

### Automated Testing:
```bash
python test_database_queries.py
```

### Debug Mode:
Enable logging in your bot to see query processing:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Database Schema

### Key Tables:
- **doctors**: Doctor information and specialties
- **patients**: Patient records with phone numbers
- **appointments**: Appointment bookings and status
- **clinics**: Hospital departments and locations

### Important Fields:
- `doctors.specialty`: Enum for filtering
- `patients.phone/whatsapp_number`: For user identification
- `appointments.status`: For filtering active appointments
- `doctors.is_active`: For showing only available doctors

## 🚨 Troubleshooting

### Common Issues:

**1. "Database not connected"**
- Check MySQL connection in `.env`
- Run `python test_mysql_connection.py`

**2. "No doctors found"**
- Run `python setup_sample_data_for_queries.py`
- Check if doctors exist in database

**3. "Bot not responding to queries"**
- Check if Rasa actions server is running
- Verify intent recognition in NLU

**4. "Patient not found"**
- Ensure phone number matches database
- Check `whatsapp_number` field in patients table

### Debug Commands:
```bash
# Test database connection
python test_mysql_connection.py

# Test specific queries
python test_database_queries.py

# Check sample data
python verify_database.py
```

## 🎉 Success Metrics

Your bot now provides:
- **Instant access** to hospital database
- **Professional responses** with complete information
- **Multi-language support** for diverse users
- **Error handling** for robust operation
- **Scalable architecture** for future enhancements

## 📞 Support

For issues or enhancements:
1. Check logs in `hospital_whatsapp_bot.log`
2. Test database connectivity
3. Verify sample data exists
4. Check WhatsApp bot connection

Your WhatsApp bot is now a powerful database query interface! 🚀