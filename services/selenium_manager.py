import asyncio
import threading
from typing import Optional, Callable
import logging
from .whatsapp_selenium import WhatsAppSelenium

logger = logging.getLogger(__name__)

class SeleniumManager:
    def __init__(self, message_callback: Optional[Callable] = None):
        self.whatsapp_selenium: Optional[WhatsAppSelenium] = None
        self.selenium_thread: Optional[threading.Thread] = None
        self.is_running = False
        self.message_callback = message_callback
        
    async def start_selenium_service(self, headless: bool = False):
        try:
            self.whatsapp_selenium = WhatsAppSelenium(headless=headless)
            
            self.selenium_thread = threading.Thread(
                target=self._run_selenium_in_thread,
                daemon=True
            )
            self.selenium_thread.start()
            
            await asyncio.sleep(2)
            logger.info("Selenium service started")
            
        except Exception as e:
            logger.error(f"Failed to start Selenium service: {e}")
            raise
    
    def _run_selenium_in_thread(self):
        try:
            self.whatsapp_selenium.setup_driver()
            self.whatsapp_selenium.open_whatsapp_web()
            self.whatsapp_selenium.wait_for_qr_scan()
            
            self.is_running = True
            self._monitor_messages()
            
        except Exception as e:
            logger.error(f"Selenium thread error: {e}")
            self.is_running = False
    
    def _monitor_messages(self):
        while self.is_running and self.whatsapp_selenium.is_logged_in:
            try:
                messages = self.whatsapp_selenium.get_unread_messages()
                
                for message in messages:
                    if self.message_callback:
                        asyncio.run_coroutine_threadsafe(
                            self.message_callback(message),
                            asyncio.get_event_loop()
                        )
                    else:
                        response = self.whatsapp_selenium.process_message(message['text'])
                        self.whatsapp_selenium.send_message(message['contact'], response)
                
                threading.Event().wait(5)
                
            except Exception as e:
                logger.error(f"Error in message monitoring: {e}")
                threading.Event().wait(10)
    
    async def send_message(self, contact: str, message: str) -> bool:
        if not self.whatsapp_selenium or not self.is_running:
            logger.error("Selenium service not running")
            return False
        
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.whatsapp_selenium.send_message,
                contact,
                message
            )
            return result
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False
    
    async def stop_selenium_service(self):
        self.is_running = False
        
        if self.whatsapp_selenium:
            try:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self.whatsapp_selenium.close)
            except Exception as e:
                logger.error(f"Error stopping Selenium: {e}")
        
        if self.selenium_thread and self.selenium_thread.is_alive():
            self.selenium_thread.join(timeout=10)
        
        logger.info("Selenium service stopped")
    
    def is_selenium_ready(self) -> bool:
        return (
            self.whatsapp_selenium is not None and 
            self.is_running and 
            self.whatsapp_selenium.is_logged_in
        )