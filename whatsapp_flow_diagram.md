# WhatsApp Hospital Bot - Visual Flow Diagram

## 🔄 **Main Conversation Flow**

```mermaid
graph TD
    A[User starts conversation] --> B{Greeting Intent?}
    B -->|Yes| C[Welcome Message + Menu Options]
    B -->|No| D{Direct Request?}
    
    C --> E{User Choice}
    D --> E
    
    E -->|Book Appointment| F[Doctor Selection Flow]
    E -->|Check Availability| G[Availability Flow]
    E -->|Cancel/Reschedule| H[Modification Flow]
    E -->|Emergency| I[Emergency Flow]
    E -->|Information| J[Info Flow]
    
    F --> K{Doctor Selection Method}
    K -->|By Name| L[Validate Doctor]
    K -->|By Specialty| M[Show Specialists]
    K -->|By Symptom| N[Recommend Doctor]
    
    L --> O{Doctor Available?}
    M --> O
    N --> O
    
    O -->|Yes| P[Date Selection]
    O -->|No| Q[Alternative Options]
    
    Q --> R{User Choice}
    R -->|Different Date| P
    R -->|Different Doctor| F
    R -->|Cancel| S[End Conversation]
    
    P --> T{Date Valid?}
    T -->|No| U[Error + Retry]
    T -->|Yes| V[Time Selection]
    
    U --> P
    
    V --> W{Slots Available?}
    W -->|No| X[Alternative Times/Dates]
    W -->|Yes| Y[Patient Information]
    
    X --> Z{User Choice}
    Z -->|Accept Alternative| Y
    Z -->|Try Different Date| P
    Z -->|Cancel| S
    
    Y --> AA[Collect Name]
    AA --> BB[Collect Phone]
    BB --> CC[Collect Symptoms/Reason]
    CC --> DD[Confirmation Screen]
    
    DD --> EE{User Confirms?}
    EE -->|Yes| FF[Book Appointment]
    EE -->|No| GG[Modify Details]
    
    GG --> HH{What to Change?}
    HH -->|Doctor| F
    HH -->|Date| P
    HH -->|Time| V
    HH -->|Details| Y
    
    FF --> II[Success Message + Details]
    II --> JJ[Offer Additional Services]
    JJ --> S
```

## 🎯 **Error Handling Flow**

```mermaid
graph TD
    A[User Input] --> B{Input Clear?}
    B -->|No| C[Clarification Request]
    C --> D{Max Retries?}
    D -->|No| E[Provide Examples]
    D -->|Yes| F[Escalate to Human]
    
    B -->|Yes| G{Valid Request?}
    G -->|No| H[Error Message]
    H --> I{Error Type}
    
    I -->|Doctor Not Found| J[Suggest Alternatives]
    I -->|Date Invalid| K[Show Valid Dates]
    I -->|Time Unavailable| L[Show Available Times]
    I -->|System Error| M[Apologize + Alternatives]
    
    J --> N[User Selects Alternative]
    K --> N
    L --> N
    M --> O[Provide Phone/Visit Options]
    
    E --> A
    N --> P[Continue Normal Flow]
    O --> Q[End with Support Info]
```

## 📱 **WhatsApp UX Patterns**

### **Message Chunking Pattern**
```
Message 1: "👋 Hello! Welcome to City Hospital."
Message 2: "I'm your appointment booking assistant."
Message 3: "What would you like to do today?"
```

### **Progressive Disclosure Pattern**
```
Level 1: "Book appointment"
Level 2: "Which doctor?" → Show 3 options
Level 3: "Dr. Patel selected" → Show availability
Level 4: "Date selected" → Show time slots
```

### **Quick Reply Pattern**
```
Text: "Which time slot works for you?"
Buttons: [9:00 AM] [10:30 AM] [2:00 PM] [4:00 PM]
```

### **Confirmation Pattern**
```
Summary Card:
📋 Appointment Details
👤 Name: Rajesh Kumar
👨‍⚕️ Doctor: Dr. Patel
📅 Date: Tomorrow, 10:30 AM

Buttons: [CONFIRM] [CHANGE]
```

## 🔄 **State Management Flow**

```mermaid
stateDiagram-v2
    [*] --> Greeting
    Greeting --> MenuSelection
    MenuSelection --> DoctorSelection
    
    DoctorSelection --> DoctorValidation
    DoctorValidation --> DateSelection : Valid
    DoctorValidation --> DoctorSelection : Invalid
    
    DateSelection --> DateValidation
    DateValidation --> TimeSelection : Valid
    DateValidation --> DateSelection : Invalid
    
    TimeSelection --> SlotValidation
    SlotValidation --> PatientInfo : Available
    SlotValidation --> TimeSelection : Unavailable
    
    PatientInfo --> NameCollection
    NameCollection --> PhoneCollection
    PhoneCollection --> SymptomsCollection
    SymptomsCollection --> Confirmation
    
    Confirmation --> Booking : Confirmed
    Confirmation --> DoctorSelection : Change Doctor
    Confirmation --> DateSelection : Change Date
    Confirmation --> TimeSelection : Change Time
    Confirmation --> PatientInfo : Change Details
    
    Booking --> Success
    Success --> [*]
    
    note right of DoctorSelection
        Supports:
        - By name
        - By specialty  
        - By symptoms
    end note
    
    note right of Confirmation
        Shows complete
        appointment summary
        with all details
    end note
```

## 🎨 **WhatsApp UI Components**

### **1. Welcome Screen**
```
┌─────────────────────────────┐
│ 👋 Hello! Welcome to        │
│ City Hospital               │
│                             │
│ I can help you:             │
│ • Book appointments         │
│ • Check availability        │
│ • Get hospital info         │
│                             │
│ What would you like to do?  │
└─────────────────────────────┘
```

### **2. Doctor Selection Card**
```
┌─────────────────────────────┐
│ 👨‍⚕️ Dr. Patel - Cardiologist  │
│ ⭐ 4.8/5 rating             │
│ 📅 Available: Mon, Wed, Fri │
│ 💰 Fee: ₹800               │
│ 📍 2nd Floor, Room 205     │
│                             │
│ [SELECT DOCTOR]             │
└─────────────────────────────┘
```

### **3. Time Slot Picker**
```
┌─────────────────────────────┐
│ 🕐 Available slots for      │
│ Tomorrow (Jan 16):          │
│                             │
│ Morning:                    │
│ [9:00 AM] [10:30 AM]       │
│                             │
│ Evening:                    │
│ [4:00 PM] [5:30 PM]        │
└─────────────────────────────┘
```

### **4. Confirmation Summary**
```
┌─────────────────────────────┐
│ 📋 Confirm Appointment      │
│                             │
│ 👤 Rajesh Kumar            │
│ 📱 9876543210              │
│ 👨‍⚕️ Dr. Patel (Cardiology)  │
│ 📅 Tomorrow, 10:30 AM      │
│ 💰 ₹800                    │
│ 🩺 Chest pain              │
│                             │
│ [CONFIRM] [CHANGE]          │
└─────────────────────────────┘
```

### **5. Success Message**
```
┌─────────────────────────────┐
│ ✅ Appointment Booked!      │
│                             │
│ 📋 ID: APT240116001        │
│ 👨‍⚕️ Dr. Patel             │
│ 📅 Tomorrow, 10:30 AM      │
│ 📍 2nd Floor, Room 205     │
│                             │
│ 📱 Reminders will be sent  │
│                             │
│ [VIEW DETAILS] [BOOK MORE]  │
└─────────────────────────────┘
```

## 🔄 **Conversation Branching Logic**

### **Intent-Based Routing**
```
User Input → NLU Processing → Intent Classification
                                      ↓
┌─────────────────────────────────────────────────────┐
│ book_appointment → Doctor Selection Flow            │
│ cancel_appointment → Cancellation Flow             │
│ check_availability → Availability Flow             │
│ emergency_help → Emergency Flow                    │
│ ask_info → Information Flow                        │
│ greet → Welcome Flow                               │
│ out_of_scope → Clarification Flow                 │
└─────────────────────────────────────────────────────┘
```

### **Context-Aware Responses**
```
Current State: DoctorSelection
User Input: "tomorrow"
Response: "I need to know which doctor first. 
          Which doctor would you like to see tomorrow?"

Current State: TimeSelection  
User Input: "tomorrow"
Response: "Great! Here are available slots for tomorrow..."
```

## 📊 **Conversation Metrics Dashboard**

### **Flow Completion Rates**
```
┌─────────────────────────────┐
│ Booking Flow Success: 87%   │
│ ├─ Doctor Selection: 95%    │
│ ├─ Date Selection: 92%      │
│ ├─ Time Selection: 89%      │
│ └─ Confirmation: 97%        │
│                             │
│ Drop-off Points:            │
│ • Time Selection (11%)      │
│ • Patient Info (8%)         │
│ • Date Selection (8%)       │
└─────────────────────────────┘
```

### **Error Recovery Rates**
```
┌─────────────────────────────┐
│ Error Types & Recovery:     │
│                             │
│ Doctor Not Found: 85%       │
│ Invalid Date: 92%           │
│ No Slots Available: 78%     │
│ Unclear Input: 65%          │
│ System Error: 45%           │
│                             │
│ Overall Recovery: 73%       │
└─────────────────────────────┘
```

This visual flow diagram provides a comprehensive overview of the WhatsApp conversation flows, showing how users navigate through the appointment booking process, how errors are handled, and what the actual WhatsApp interface components look like.