# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from services.whatsapp import WhatsAppService
from services.scheduler import SchedulerService
from routes.attendance import router as attendance_router
from routes.webhook import router as webhook_router

# Initialize services
whatsapp_service = WhatsAppService()
scheduler_service = SchedulerService(whatsapp_service)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up the application...")
    scheduler_service.start()
    print("Scheduler started successfully!")
    
    yield
    
    # Shutdown
    print("Shutting down the application...")
    scheduler_service.stop()
    print("Scheduler stopped.")

app = FastAPI(
    title="WhatsApp Attendance Bot",
    description="Automated attendance tracking via WhatsApp",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(attendance_router, prefix="/api/attendance", tags=["attendance"])
app.include_router(webhook_router, prefix="/webhook", tags=["webhook"])

@app.get("/")
async def root():
    return {"message": "WhatsApp Attendance Bot is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "scheduler": scheduler_service.is_running()}

@app.get("/test-whatsapp")
async def test_whatsapp():
    success = whatsapp_service.send_message("Hello from FastAPI! Bot is working correctly.")
    return {"status": "sent" if success else "failed"}
