#!/usr/bin/env python3
"""
Hospital WhatsApp Bot - Integrated System
Runs the complete hospital appointment system with WhatsApp bot
"""

import logging
from appointment_reminder_scheduler import AppointmentReminderScheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('hospital_whatsapp_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    """Main function to run the hospital WhatsApp bot system"""
    print("🏥 Hospital WhatsApp Bot System")
    print("=" * 50)
    print("🤖 Starting integrated appointment system with WhatsApp bot...")
    print("📱 Make sure to scan the WhatsApp QR code when prompted")
    print("⏰ System will check for appointments every minute")
    print("💬 WhatsApp bot will respond to patient messages")
    print("🛑 Press Ctrl+C to stop")
    print()
    
    scheduler = AppointmentReminderScheduler()
    
    try:
        scheduler.start_scheduler()
    except KeyboardInterrupt:
        logger.info("System interrupted by user")
        print("\n🛑 System stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"❌ Error: {e}")
    finally:
        scheduler.cleanup()
        print("✅ System shutdown complete")

if __name__ == "__main__":
    main()