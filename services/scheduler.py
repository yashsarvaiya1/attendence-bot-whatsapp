# services/scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import pytz
from services.whatsapp import WhatsAppService
from db import attendance_collection
from models.attendance import DailyAttendance
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SchedulerService:
    def __init__(self, whatsapp_service: WhatsAppService):
        self.whatsapp_service = whatsapp_service
        self.scheduler = AsyncIOScheduler(timezone=pytz.timezone("Asia/Kolkata"))
        self.timezone = pytz.timezone("Asia/Kolkata")

    def send_reminder(self, message: str):
        """Send a reminder message."""
        try:
            success = self.whatsapp_service.send_message(message)
            if success:
                logger.info(f"Reminder sent successfully: {message}")
            else:
                logger.error(f"Failed to send reminder: {message}")
        except Exception as e:
            logger.error(f"Error sending reminder: {e}")

    def send_summary(self):
        """Generate and send daily attendance summary."""
        try:
            today = datetime.now(self.timezone).strftime("%Y-%m-%d")
            doc = attendance_collection.find_one({"date": today})
            
            if not doc:
                message = f"No attendance records found for {today}."
                self.whatsapp_service.send_message(message)
                logger.info(f"No records found for {today}")
                return

            attendance = DailyAttendance(**doc)
            summary_lines = [f"📊 Attendance Summary for {today}:", ""]
            
            if not attendance.records:
                summary_lines.append("No attendance records submitted today.")
            else:
                for name, record in attendance.records.items():
                    if record.status == "absent":
                        summary_lines.append(f"❌ {name.capitalize()} - absent")
                    else:
                        in_time = record.in_time or "N/A"
                        out_time = record.out_time or "N/A"
                        summary_lines.append(f"✅ {name.capitalize()} - {in_time} - {out_time}")
            
            summary = "\n".join(summary_lines)
            success = self.whatsapp_service.send_message(summary)
            
            if success:
                logger.info(f"Daily summary sent for {today}")
            else:
                logger.error(f"Failed to send daily summary for {today}")
                
        except Exception as e:
            logger.error(f"Error generating/sending summary: {e}")

    def start(self):
        """Start the scheduler with reminder and summary jobs."""
        try:
            # 10:00 AM daily reminder
            self.scheduler.add_job(
                self.send_reminder,
                trigger=CronTrigger(hour=10, minute=0, timezone=self.timezone),
                args=["⏰ Good morning! Please submit today's attendance.\n\nFormat: Name Time in/out."],
                id="morning_reminder",
                replace_existing=True
            )
            
            # 5:00 PM daily reminder
            self.scheduler.add_job(
                self.send_reminder,
                trigger=CronTrigger(hour=17, minute=0, timezone=self.timezone),
                args=["submit attendance! Don't forget to mark out time."],
                id="evening_reminder",
                replace_existing=True
            )
            
            # 5:30 PM daily summary
            self.scheduler.add_job(
                self.send_summary,
                trigger=CronTrigger(hour=17, minute=30, timezone=self.timezone),
                id="daily_summary",
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info("✅ Scheduler started with jobs at 10:00 AM, 5:00 PM, and 5:30 PM IST")
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}")
            raise

    def stop(self):
        """Stop the scheduler."""
        try:
            if self.scheduler.running:
                self.scheduler.shutdown(wait=False)
                logger.info("Scheduler stopped.")
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}")

    def is_running(self) -> bool:
        """Check if scheduler is running."""
        return self.scheduler.running if hasattr(self.scheduler, 'running') else False

    def get_jobs(self):
        """Get list of scheduled jobs for debugging."""
        return [
            {
                "id": job.id,
                "next_run": str(job.next_run_time),
                "trigger": str(job.trigger)
            }
            for job in self.scheduler.get_jobs()
        ]
