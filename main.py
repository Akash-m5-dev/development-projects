from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import asyncio
from api.whatsapp_controller import router as whatsapp_router
from services.whatsapp_listener import WhatsAppListener

whatsapp_listener = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global whatsapp_listener
    whatsapp_listener = WhatsAppListener()
    asyncio.create_task(whatsapp_listener.start_listening())
    yield
    if whatsapp_listener:
        await whatsapp_listener.stop_listening()

app = FastAPI(
    title="Hospital WhatsApp Bot",
    description="WhatsApp appointment booking system",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(whatsapp_router, prefix="/api/whatsapp", tags=["whatsapp"])

@app.get("/")
async def root():
    return {"message": "Hospital WhatsApp Bot API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)