# routes/attendance.py
from fastapi import APIRouter, HTTPException
from datetime import datetime
import pytz
from db import attendance_collection
from models.attendance import DailyAttendance, AttendanceRecord
from utils.parser import parse_attendance_message
from typing import Dict, Any

router = APIRouter()

@router.post("/submit")
async def submit_attendance(message: str):
    """Submit attendance via parsed message"""
    try:
        # Parse the attendance message
        parsed_data = parse_attendance_message(message)
        
        if not parsed_data:
            raise HTTPException(status_code=400, detail="Could not parse attendance message")
        
        # Get current date in IST
        today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%Y-%m-%d")
        
        # Update attendance records
        result, current_records = update_attendance_records_with_status(today, parsed_data)
        
        return {
            "status": "success",
            "date": today,
            "updated_records": list(parsed_data.keys()),
            "current_status": {name: {"in_time": record.in_time, "out_time": record.out_time, "status": record.status} 
                             for name, record in current_records.items()},
            "message": f"Updated attendance for {len(parsed_data)} person(s)"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/today")
async def get_today_attendance():
    """Get today's attendance records"""
    try:
        today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%Y-%m-%d")
        doc = attendance_collection.find_one({"date": today})
        
        if not doc:
            return {"date": today, "records": {}}
        
        return DailyAttendance(**doc).dict()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/date/{date}")
async def get_attendance_by_date(date: str):
    """Get attendance records for a specific date (YYYY-MM-DD)"""
    try:
        doc = attendance_collection.find_one({"date": date})
        
        if not doc:
            return {"date": date, "records": {}}
        
        return DailyAttendance(**doc).dict()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary/{date}")
async def get_attendance_summary(date: str):
    """Get formatted attendance summary for a specific date"""
    try:
        doc = attendance_collection.find_one({"date": date})
        
        if not doc:
            return {"date": date, "summary": "No attendance records found"}
        
        attendance = DailyAttendance(**doc)
        summary_lines = [f"Attendance Summary for {date}:", ""]
        
        if not attendance.records:
            summary_lines.append("No attendance records submitted.")
        else:
            for name, record in attendance.records.items():
                if record.status == "absent":
                    summary_lines.append(f"{name.capitalize()} - absent")
                else:
                    in_time = record.in_time or "N/A"
                    out_time = record.out_time or "N/A"
                    summary_lines.append(f"{name.capitalize()} - {in_time} - {out_time}")
        
        return {
            "date": date,
            "summary": "\n".join(summary_lines),
            "total_records": len(attendance.records)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def update_attendance_records_with_status(date: str, parsed_data: Dict[str, Dict[str, Any]]) -> tuple[bool, Dict[str, Any]]:
    """Update attendance records in database and return success status with current records"""
    try:
        # Get existing document or create new one
        existing_doc = attendance_collection.find_one({"date": date})
        
        if existing_doc:
            daily_attendance = DailyAttendance(**existing_doc)
        else:
            daily_attendance = DailyAttendance(date=date, records={})
        
        # Update records (latest write wins)
        for name, data in parsed_data.items():
            name_key = name.lower()
            
            if name_key not in daily_attendance.records:
                daily_attendance.records[name_key] = AttendanceRecord()
            
            record = daily_attendance.records[name_key]
            
            # Update based on parsed data
            if data.get("status") == "absent":
                record.status = "absent"
                record.in_time = None
                record.out_time = None
            else:
                record.status = "present"
                if data.get("type") == "in":
                    record.in_time = data.get("time")
                elif data.get("type") == "out":
                    record.out_time = data.get("time")
        
        # Save to database using upsert
        attendance_collection.replace_one(
            {"date": date},
            daily_attendance.dict(),
            upsert=True
        )
        
        return True, daily_attendance.records
        
    except Exception as e:
        print(f"Error updating attendance records: {e}")
        return False, {}

def update_attendance_records(date: str, parsed_data: Dict[str, Dict[str, Any]]) -> bool:
    """Update attendance records in database"""
    try:
        # Get existing document or create new one
        existing_doc = attendance_collection.find_one({"date": date})
        
        if existing_doc:
            daily_attendance = DailyAttendance(**existing_doc)
        else:
            daily_attendance = DailyAttendance(date=date, records={})
        
        # Update records (latest write wins)
        for name, data in parsed_data.items():
            name_key = name.lower()
            
            if name_key not in daily_attendance.records:
                daily_attendance.records[name_key] = AttendanceRecord()
            
            record = daily_attendance.records[name_key]
            
            # Update based on parsed data
            if data.get("status") == "absent":
                record.status = "absent"
                record.in_time = None
                record.out_time = None
            else:
                record.status = "present"
                if data.get("type") == "in":
                    record.in_time = data.get("time")
                elif data.get("type") == "out":
                    record.out_time = data.get("time")
        
        # Save to database using upsert
        attendance_collection.replace_one(
            {"date": date},
            daily_attendance.dict(),
            upsert=True
        )
        
        return True
        
    except Exception as e:
        print(f"Error updating attendance records: {e}")
        return False
