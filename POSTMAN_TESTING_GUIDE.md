# Hospital Appointment System - Postman Testing Guide

## 📋 Overview
This guide provides comprehensive instructions for testing the Hospital Appointment System API using Postman.

## 🚀 Quick Setup

### 1. Import Collection
1. Open Postman
2. Click **Import** button
3. Select `Hospital_API_Postman_Collection.json`
4. Collection will be imported with all endpoints and test data

### 2. Environment Setup
Create a new environment in Postman with these variables:

| Variable | Value | Description |
|----------|-------|-------------|
| `base_url` | `http://localhost:8000` | API server URL |
| `patient_phone` | `+1-555-1001` | Test patient phone number |
| `test_message` | `I want to book an appointment` | Sample message |

### 3. Start the System
```bash
# Terminal 1: Start API server
python main_simple.py

# Terminal 2: Start reminder scheduler (optional)
python run_reminder_scheduler_simple.py
```

## 📊 API Endpoints

### System Health & Status

#### 1. Health Check
- **Method**: GET
- **URL**: `{{base_url}}/health`
- **Purpose**: Verify API server is running
- **Expected Response**:
```json
{
  "status": "healthy",
  "message": "Hospital system is running"
}
```

#### 2. System Status
- **Method**: GET
- **URL**: `{{base_url}}/status`
- **Purpose**: Get database statistics
- **Expected Response**:
```json
{
  "status": "healthy",
  "database": "connected",
  "clinics": 1,
  "doctors": 3,
  "patients": 3,
  "appointments": 10
}
```

#### 3. Root Endpoint
- **Method**: GET
- **URL**: `{{base_url}}/`
- **Purpose**: Basic API information
- **Expected Response**:
```json
{
  "message": "Hospital WhatsApp Bot API"
}
```

### WhatsApp Integration

#### 1. Send WhatsApp Message
- **Method**: POST
- **URL**: `{{base_url}}/api/whatsapp/send`
- **Purpose**: Send message to patient
- **Body**:
```json
{
  "phone": "+1-555-1001",
  "message": "Hello! Your appointment is confirmed for tomorrow at 2 PM with Dr. Smith.",
  "success": true
}
```
- **Expected Response**:
```json
{
  "status": "sent",
  "phone": "+1-555-1001"
}
```

#### 2. Process Incoming Message
- **Method**: POST
- **URL**: `{{base_url}}/api/whatsapp/process`
- **Purpose**: Process patient message
- **Body**:
```json
{
  "phone": "+1-555-1001",
  "message": "I want to book an appointment",
  "timestamp": "2024-01-11T10:30:00Z",
  "message_type": "text"
}
```
- **Expected Response**:
```json
{
  "status": "processing",
  "phone": "+1-555-1001"
}
```

#### 3. Get Pending Messages
- **Method**: GET
- **URL**: `{{base_url}}/api/whatsapp/messages`
- **Purpose**: Retrieve queued messages
- **Expected Response**:
```json
{
  "messages": [],
  "count": 0
}
```

#### 4. WhatsApp Webhook (Receive)
- **Method**: POST
- **URL**: `{{base_url}}/api/whatsapp/webhook`
- **Purpose**: Receive messages from WhatsApp Business API
- **Body**: WhatsApp Business API webhook payload
- **Expected Response**:
```json
{
  "status": "received"
}
```

#### 5. Verify Webhook
- **Method**: GET
- **URL**: `{{base_url}}/api/whatsapp/webhook?hub.mode=subscribe&hub.verify_token=hospital_bot_token_123&hub.challenge=12345`
- **Purpose**: Verify webhook for WhatsApp Business API
- **Expected Response**: `12345` (the challenge value)

## 🧪 Test Scenarios

### Scenario 1: Book Appointment
```json
{
  "phone": "+1-555-1001",
  "message": "I want to book an appointment with Dr. Smith for tomorrow at 2 PM",
  "timestamp": "2024-01-11T10:30:00Z",
  "message_type": "text"
}
```

### Scenario 2: Cancel Appointment
```json
{
  "phone": "+1-555-1001",
  "message": "I need to cancel my appointment for tomorrow",
  "timestamp": "2024-01-11T10:30:00Z",
  "message_type": "text"
}
```

### Scenario 3: Reschedule Appointment
```json
{
  "phone": "+1-555-1001",
  "message": "Can I reschedule my appointment to next week?",
  "timestamp": "2024-01-11T10:30:00Z",
  "message_type": "text"
}
```

### Scenario 4: General Inquiry
```json
{
  "phone": "+1-555-1001",
  "message": "What are your hospital hours?",
  "timestamp": "2024-01-11T10:30:00Z",
  "message_type": "text"
}
```

## 📱 Reminder System Testing

### Send Appointment Reminder
- **Method**: POST
- **URL**: `{{base_url}}/api/whatsapp/send`
- **Body**:
```json
{
  "phone": "+1-555-1001",
  "message": "🏥 APPOINTMENT REMINDER\n\nHello John!\n\nYou have an upcoming appointment:\n\n📅 Date: January 12, 2024\n🕐 Time: 02:00 PM\n👨‍⚕️ Doctor: Dr. John Smith\n🏥 Clinic: City General Hospital\n📍 Address: 123 Main Street, Downtown\n\nPlease arrive 15 minutes early for check-in.\n\nTo reschedule or cancel, please call us at +1-555-0123\n\nThank you!",
  "success": true
}
```

## 🔧 Testing Workflow

### 1. Basic System Test
1. **Health Check** - Verify API is running
2. **System Status** - Check database connection
3. **Root Endpoint** - Confirm API information

### 2. WhatsApp Integration Test
1. **Send Message** - Test outgoing messages
2. **Process Message** - Test incoming message handling
3. **Get Messages** - Check message queue
4. **Webhook Verification** - Test webhook setup

### 3. Message Processing Test
1. **Book Appointment** - Test appointment booking flow
2. **Cancel Appointment** - Test cancellation flow
3. **Reschedule** - Test rescheduling flow
4. **General Inquiry** - Test general responses

### 4. Reminder System Test
1. **Create Test Appointments** - Run `python create_test_appointments.py`
2. **Check Appointments** - Run `python check_appointments.py`
3. **Send Reminder** - Test reminder message format
4. **Monitor Scheduler** - Watch scheduler logs

## 📊 Expected Responses

### Success Response Format
```json
{
  "status": "success",
  "data": {...},
  "message": "Operation completed successfully"
}
```

### Error Response Format
```json
{
  "detail": "Error description",
  "status_code": 400
}
```

## 🚨 Troubleshooting

### Common Issues

1. **Connection Refused**
   - Ensure API server is running: `python main_simple.py`
   - Check URL: `http://localhost:8000`

2. **404 Not Found**
   - Verify endpoint paths
   - Check collection variables

3. **500 Internal Server Error**
   - Check server logs
   - Verify database connection

4. **Timeout Errors**
   - Increase Postman timeout settings
   - Check server performance

### Debug Steps
1. Check server console for errors
2. Verify environment variables
3. Test individual endpoints
4. Check request/response formats

## 📝 Test Data

### Sample Patient Data
```json
{
  "name": "Alice Wilson",
  "phone": "+1-555-1001",
  "whatsapp": "+1-555-1001",
  "email": "alice.wilson@email.com"
}
```

### Sample Doctor Data
```json
{
  "name": "Dr. John Smith",
  "specialty": "Cardiology",
  "phone": "+1-555-0101",
  "fee": 200
}
```

### Sample Appointment Data
```json
{
  "date": "2024-01-12T14:00:00Z",
  "duration": 30,
  "status": "scheduled",
  "type": "consultation"
}
```

## 🎯 Performance Testing

### Load Testing Endpoints
1. **Health Check** - High frequency testing
2. **Send Message** - Bulk message testing
3. **Process Message** - Concurrent message processing
4. **Webhook** - High volume webhook testing

### Metrics to Monitor
- Response time
- Success rate
- Error rate
- Throughput
- Memory usage

## 🔒 Security Testing

### Authentication Tests
- Test without tokens
- Test with invalid tokens
- Test with expired tokens

### Input Validation Tests
- SQL injection attempts
- XSS attempts
- Invalid JSON payloads
- Oversized requests

## 📈 Monitoring

### Key Metrics
- API response times
- Error rates
- Message processing speed
- Database query performance
- Memory and CPU usage

### Logging
- Check `reminder_scheduler.log`
- Monitor console output
- Review error logs

This comprehensive testing guide ensures your Hospital Appointment System API is thoroughly tested and production-ready!