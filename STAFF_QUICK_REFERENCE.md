# 🏥 Hospital WhatsApp Bot - Staff Quick Reference

## 🚀 **How to Start the System**

```bash
python run_hospital_whatsapp_bot.py
```

1. **Scan QR Code** - WhatsApp Web will open, scan with your phone
2. **System Active** - Bot monitors messages automatically
3. **Press Ctrl+C** - To stop the system

---

## 📱 **What Patients Can Ask**

| **Patient Says** | **Bot Response Type** |
|------------------|----------------------|
| "hello", "hi" | Welcome message + menu options |
| "appointment", "book" | Appointment booking instructions |
| "hours", "when open" | Hospital operating hours |
| "location", "address" | Hospital address + directions |
| "emergency", "urgent" | Emergency contact information |
| "doctors", "departments" | List of medical departments |
| "insurance", "payment" | Payment and insurance info |
| "cancel", "reschedule" | Appointment change instructions |
| "test", "bot" | Bot status confirmation |
| Anything else | Generic help message + phone number |

---

## ⚡ **Quick Test Commands**

To test if the bot is working, send these messages:

1. **"test"** → Should respond with bot status
2. **"hello"** → Should give welcome message
3. **"appointment"** → Should give booking instructions
4. **"hours"** → Should show hospital hours

---

## 🔧 **System Features**

### **Automatic Functions:**
- ✅ Responds to patient messages instantly
- ✅ Sends appointment reminders (every minute check)
- ✅ Saves all data to MySQL database
- ✅ Works 24/7 once started
- ✅ Handles multiple conversations

### **What Bot Does:**
- ✅ Provides hospital information
- ✅ Guides appointment process
- ✅ Gives emergency contacts
- ✅ Directs complex questions to staff

### **What Bot Doesn't Do:**
- ❌ Actually book appointments
- ❌ Access patient records
- ❌ Give medical advice
- ❌ Handle payments

---

## 📞 **When Patients Need Human Help**

The bot automatically directs patients to call **(555) 123-4567** for:
- Actual appointment booking
- Medical questions
- Insurance verification
- Billing issues
- Complex requests

---

## 🚨 **Emergency Handling**

When patients mention:
- "emergency", "urgent", "pain", "911"

**Bot Response:**
- Tells them to call 911 immediately
- Provides emergency department address
- Gives 24/7 emergency line number

---

## 📊 **System Monitoring**

### **Log Files:**
- `hospital_whatsapp_bot.log` - System activity
- `reminder_scheduler.log` - Appointment reminders

### **What to Watch For:**
- ✅ "WhatsApp connected successfully"
- ✅ "Message monitoring started"
- ✅ "NEW INCOMING MESSAGE" (when patients write)
- ✅ "Sent: [BOT]" (when bot responds)

### **Common Issues:**
- **No responses** → Check if in WhatsApp chat
- **Chrome crashes** → Restart the system
- **QR code expired** → Scan again

---

## 🔄 **Daily Operations**

### **Morning Startup:**
1. Run `python run_hospital_whatsapp_bot.py`
2. Scan QR code if needed
3. Verify bot responds to "test" message
4. System runs automatically all day

### **Evening Shutdown:**
1. Press Ctrl+C to stop
2. Check logs for any issues
3. System can run 24/7 if preferred

---

## 📋 **Customization**

To change bot responses, edit the `process_message` method in:
`services/whatsapp_selenium_working.py`

**Example locations to update:**
- Hospital name: "City General Hospital"
- Phone numbers: "(555) 123-4567"
- Address: "123 Hospital Street"
- Department list
- Operating hours

---

## 🆘 **Troubleshooting**

| **Problem** | **Solution** |
|-------------|--------------|
| Bot not responding | Make sure you're in a WhatsApp chat |
| Chrome won't start | Close all Chrome windows, restart |
| QR code won't scan | Refresh WhatsApp Web page |
| Database errors | Check MySQL connection in `.env` |
| Messages not detected | Try sending "test" to verify |

---

## 📞 **Support Contacts**

- **System Issues:** Check log files first
- **WhatsApp Problems:** Restart browser/system
- **Database Issues:** Verify MySQL connection
- **Bot Responses:** Edit message templates

**Remember:** The bot is a helper tool - complex patient needs should always be handled by staff!