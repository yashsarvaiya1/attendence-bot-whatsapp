# models/attendance.py
from pydantic import BaseModel
from typing import Dict, Optional

class AttendanceRecord(BaseModel):
    in_time: Optional[str] = None  # e.g., "09:00"
    out_time: Optional[str] = None  # e.g., "17:30"
    status: str = "present"  # "present" or "absent"

class DailyAttendance(BaseModel):
    date: str  # "YYYY-MM-DD"
    records: Dict[str, AttendanceRecord] = {}  # Keyed by lowercase name
