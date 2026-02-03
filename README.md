# Hospital Appointment Booking System

A comprehensive WhatsApp-based hospital appointment booking system with automated reminders, built with FastAPI, SQLAlchemy, Selenium, and APScheduler.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Chrome browser
- ChromeDriver (automatically managed)

### 1. Automated Setup
```bash
# Clone the repository
git clone <repository-url>
cd hospital-appointment-system

# Run automated setup
python setup_project.py
```

### 2. Manual Setup (Alternative)
```bash
# Install dependencies
pip install -r requirements.txt

# Setup database
python sample_data.py

# Create environment file
cp .env.example .env  # Edit as needed
```

## 🏃‍♂️ Running the System

### Option 1: Using the Project Runner (Recommended)
```bash
# Show available commands
python run_project.py

# Run API server
python run_project.py api

# Run appointment reminder scheduler
python run_project.py scheduler

# Run WhatsApp listener only
python run_project.py whatsapp

# Check system status
python run_project.py status
```

### Option 2: Manual Commands
```bash
# Run API server
python main.py

# Run appointment reminder scheduler
python run_reminder_scheduler.py

# Setup database with sample data
python sample_data.py
```

## 📱 WhatsApp Integration Setup

1. **Start the scheduler or WhatsApp service**
2. **Chrome browser will open automatically**
3. **Scan QR code with your WhatsApp mobile app**
4. **Keep the browser window open**
5. **System will automatically monitor and respond to messages**

## 🔧 System Components

### 1. FastAPI Server (`main.py`)
- RESTful API for appointment management
- WhatsApp webhook integration
- CORS enabled for frontend integration
- Available at: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

### 2. Appointment Reminder Scheduler (`appointment_reminder_scheduler.py`)
- Runs every minute using APScheduler
- Finds appointments in next 24 hours
- Sends WhatsApp reminders automatically
- Marks reminders as sent to avoid duplicates

### 3. WhatsApp Selenium Service (`services/whatsapp_selenium.py`)
- Automates WhatsApp Web
- Sends and receives messages
- Handles QR code authentication
- Processes incoming messages

### 4. Database Layer (`database.py`, `models/`)
- SQLAlchemy ORM with SQLite (default)
- Models: Clinic, Doctor, Patient, Appointment
- Automatic table creation
- Sample data generation

## 📊 API Endpoints

### Health Check
```bash
GET /health
```

### WhatsApp Endpoints
```bash
POST /api/whatsapp/send-message
POST /api/whatsapp/webhook
GET /api/whatsapp/status
```

## 🗄️ Database Schema

### Tables
- **clinics**: Hospital/clinic information
- **doctors**: Doctor profiles and specialties
- **patients**: Patient information and contact details
- **appointments**: Appointment bookings and status

### Key Features
- Automatic timestamp tracking
- Enum-based status management
- Relationship mapping
- Validation constraints

## ⚙️ Configuration

### Environment Variables (`.env`)
```env
DATABASE_URL=sqlite:///./hospital.db
API_HOST=0.0.0.0
API_PORT=8000
WHATSAPP_HEADLESS=false
REMINDER_HOURS_AHEAD=24
LOG_LEVEL=INFO
```

### Reminder Settings
- **Check Interval**: Every 1 minute
- **Reminder Window**: 24 hours before appointment
- **Message Format**: Customizable templates
- **Retry Logic**: Built-in error handling

## 🧪 Testing

```bash
# Run all tests
python run_project.py test

# Test specific components
python test_rasa_integration.py
```

## 📝 Sample Data

The system includes sample data for testing:
- 1 Hospital clinic
- 3 Doctors (Cardiology, Pediatrics, Orthopedics)
- 3 Patients with WhatsApp numbers
- 10 Sample appointments

```bash
# Create sample data
python sample_data.py

# View sample data
python run_project.py status
```

## 🔍 Monitoring & Logs

### Log Files
- `reminder_scheduler.log` - Reminder system logs
- `app.log` - Application logs
- Console output for real-time monitoring

### Health Monitoring
```bash
# Check system status
curl http://localhost:8000/health

# View database stats
python run_project.py status
```

## 🚨 Troubleshooting

### Common Issues

1. **Chrome/ChromeDriver Issues**
   ```bash
   # Install Chrome browser
   # ChromeDriver is auto-managed by selenium
   ```

2. **WhatsApp QR Code Not Appearing**
   ```bash
   # Ensure Chrome is not running in headless mode
   # Check WHATSAPP_HEADLESS=false in .env
   ```

3. **Database Connection Errors**
   ```bash
   # Recreate database
   python sample_data.py
   ```

4. **Port Already in Use**
   ```bash
   # Change port in .env or kill existing process
   lsof -ti:8000 | xargs kill -9
   ```

### Debug Mode
```bash
# Run with debug logging
LOG_LEVEL=DEBUG python main.py
```

## 🔒 Security Considerations

- **WhatsApp Session**: Stored locally in `./whatsapp_session`
- **Database**: SQLite file with local access
- **API**: No authentication (add as needed)
- **CORS**: Currently allows all origins

## 🚀 Production Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python sample_data.py

EXPOSE 8000
CMD ["python", "main.py"]
```

### Production Checklist
- [ ] Use PostgreSQL/MySQL instead of SQLite
- [ ] Add authentication and authorization
- [ ] Configure proper CORS settings
- [ ] Set up SSL/TLS certificates
- [ ] Implement proper logging and monitoring
- [ ] Add backup and recovery procedures

## 📚 Project Structure

```
hospital-appointment-system/
├── main.py                          # FastAPI application
├── appointment_reminder_scheduler.py # APScheduler reminder system
├── run_reminder_scheduler.py        # Reminder scheduler runner
├── setup_project.py                 # Automated setup script
├── run_project.py                   # Project runner with commands
├── database.py                      # Database configuration
├── sample_data.py                   # Sample data generation
├── requirements.txt                 # Python dependencies
├── .env                            # Environment configuration
├── api/
│   └── whatsapp_controller.py      # WhatsApp API endpoints
├── services/
│   ├── database_service.py         # Database operations
│   ├── whatsapp_selenium.py        # WhatsApp automation
│   ├── whatsapp_listener.py        # Message listener
│   └── reminder_scheduler.py       # Reminder service
├── models/
│   ├── base.py                     # Base model
│   ├── clinic.py                   # Clinic model
│   ├── doctor.py                   # Doctor model
│   ├── patient.py                  # Patient model
│   └── appointment.py              # Appointment model
└── data/
    ├── lookup_tables.yml           # Medical terminology
    ├── regex.yml                   # Pattern matching
    └── synonyms.yml                # Synonym mappings
```

## Features

### Supported Intents
- **Book Appointment**: Schedule new appointments with doctors
- **Cancel Appointment**: Cancel existing appointments
- **Reschedule Appointment**: Change appointment date/time
- **Check Doctor Availability**: View available slots for doctors
- **Check Clinic Timings**: Get hospital/department operating hours
- **Ask Appointment Details**: View patient's appointments
- **Ask Doctor Info**: Get doctor information and specializations
- **Emergency Help**: Handle urgent medical situations
- **Location & Directions**: Hospital location and directions
- **Fees & Payment**: Consultation fees and payment methods

### Entity Recognition
- **doctor_name**: Doctor names (Dr. Smith, Dr. Johnson, etc.)
- **doctor_specialty**: Medical specializations (cardiologist, orthopedic, etc.)
- **department**: Hospital departments (cardiology, emergency, etc.)
- **date**: Appointment dates (tomorrow, next Monday, 15th January)
- **time**: Appointment times (2 PM, 10:30 AM, morning)
- **symptoms**: Patient symptoms (fever, chest pain, headache)
- **appointment_type**: Type of visit (consultation, follow-up, checkup)
- **phone_number**: Patient contact numbers
- **appointment_id**: Appointment reference numbers

### Advanced Features
- **Form Handling**: Guided appointment booking with slot filling
- **Validation**: Input validation for names, dates, times
- **Lookup Tables**: Comprehensive medical terminology
- **Regex Patterns**: Pattern matching for dates, times, IDs
- **Fallback Handling**: Graceful handling of unrecognized inputs
- **Multi-turn Conversations**: Context-aware dialogue management

## File Structure

```
├── nlu.yml              # Training examples for intents and entities
├── domain.yml           # Bot domain with intents, entities, slots, responses
├── stories.yml          # Conversation flow examples
├── rules.yml            # Rule-based conversation patterns
├── config.yml           # NLU and Core pipeline configuration
├── actions.py           # Custom actions for backend integration
├── endpoints.yml        # Action server and tracker store configuration
├── data/
│   ├── lookup_tables.yml # Medical terminology lookup tables
│   └── regex.yml        # Regular expression patterns
└── README.md           # This file
```

## Configuration Options

### Standard Configuration (config.yml)
- Basic NLU pipeline for English conversations
- Suitable for development and testing
- Faster training and inference

### Optimized Configuration (config_optimized.yml)
- **Enhanced for Indian English**: Supports Hindi transliterations and code-mixing
- **Medical Domain Specialized**: Optimized for healthcare conversations
- **Multilingual BERT**: Uses LaBSE for cross-lingual understanding
- **Higher Accuracy**: Tuned for medical domain precision
- **Production Ready**: Optimized for deployment

#### Key Features of Optimized Config:
- **Language Support**: English + Indian English with Hindi terms
- **Medical Vocabulary**: 500+ medical terms in both languages
- **Advanced NLP**: 3-layer transformer with BERT integration
- **Cultural Context**: Indian healthcare terminology and expressions
- **Higher Thresholds**: Conservative confidence levels for medical accuracy

### Usage:
```bash
# Standard training
rasa train --config config.yml

# Optimized training (recommended for production)
rasa train --config config_optimized.yml
```

### 3. Start Action Server
```bash
rasa run actions
```

### 4. Test the Bot
```bash
# Interactive testing
rasa shell

# Test NLU only
rasa shell nlu
```

### 5. Run Rasa Server
```bash
rasa run --enable-api --cors "*"
```

## Integration with Spring Boot Backend

The custom actions in `actions.py` are designed to integrate with a Spring Boot backend API. Update the `BACKEND_URL` constant to match your backend server:

```python
BACKEND_URL = "http://localhost:8080/api"
```

### Required Backend Endpoints

- `POST /api/appointments/book` - Book new appointment
- `DELETE /api/appointments/cancel` - Cancel appointment
- `PUT /api/appointments/reschedule` - Reschedule appointment
- `GET /api/doctors/availability` - Check doctor availability
- `GET /api/hospital/timings` - Get clinic timings
- `GET /api/appointments/patient/{phone}` - Get patient appointments
- `GET /api/doctors/info` - Get doctor information

## Example Conversations

### Booking an Appointment
```
User: I want to book an appointment with Dr. Smith tomorrow at 2 PM
Bot: I'll help you book an appointment. May I have your full name?
User: John Doe
Bot: Could you briefly describe your symptoms?
User: Chest pain
Bot: Please confirm your appointment:
     Patient: John Doe
     Doctor: Dr. Smith
     Date: Tomorrow
     Time: 2 PM
     Shall I confirm this booking?
User: Yes
Bot: ✅ Appointment booked successfully!
```

### Checking Doctor Availability
```
User: Is Dr. Johnson available tomorrow?
Bot: 🗓️ Available appointments:
     📅 Tomorrow at 10:00 AM - Dr. Johnson
     📅 Tomorrow at 2:00 PM - Dr. Johnson
     📅 Tomorrow at 4:00 PM - Dr. Johnson
     Which slot would you like to book?
```

### Cancelling an Appointment
```
User: Cancel my appointment with Dr. Smith tomorrow
Bot: ✅ Appointment cancelled successfully!
     📋 Cancelled Appointment: APT12345
     👨‍⚕️ Doctor: Dr. Smith
     📅 Date: Tomorrow
```

## Customization

### Adding New Intents
1. Add training examples to `nlu.yml`
2. Define responses in `domain.yml`
3. Create stories in `stories.yml`
4. Add custom actions if needed in `actions.py`

### Adding New Entities
1. Add entity examples to `nlu.yml`
2. Define entity in `domain.yml`
3. Add to lookup tables if applicable
4. Create regex patterns if needed

### Modifying Responses
Update the `responses` section in `domain.yml` to customize bot messages.

## Testing

### NLU Testing
```bash
rasa test nlu --nlu data/nlu.yml
```

### Core Testing
```bash
rasa test core --stories data/stories.yml
```

### End-to-End Testing
```bash
rasa test
```

## Deployment

### Docker Deployment
```dockerfile
FROM rasa/rasa:latest

COPY . /app
WORKDIR /app

RUN rasa train

CMD ["rasa", "run", "--enable-api", "--cors", "*"]
```

### Production Considerations
- Use PostgreSQL/MySQL for tracker store
- Implement proper logging
- Add authentication for API endpoints
- Set up monitoring and analytics
- Configure SSL/TLS for secure communication

## WhatsApp Integration

This bot is designed to work with WhatsApp Web automation. The phone number from WhatsApp is used as the sender ID for patient identification.

### Message Flow
1. WhatsApp Web captures incoming messages
2. Messages are sent to Rasa via webhook
3. Rasa processes intent and entities
4. Custom actions call Spring Boot backend
5. Response is sent back to WhatsApp

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add training examples and test cases
4. Submit a pull request

## License

This project is open-source and available under the MIT License.