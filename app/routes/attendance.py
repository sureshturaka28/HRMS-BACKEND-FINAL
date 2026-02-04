from fastapi import APIRouter, HTTPException
from app.database import db
from app.schemas import AttendanceCreate
from datetime import date
from pymongo.errors import DuplicateKeyError

router = APIRouter()


# Mark Attendance
@router.post("/", status_code=201)
async def mark_attendance(attendance: AttendanceCreate):

    # Prevent future date
    if attendance.date > date.today():
        raise HTTPException(
            status_code=400,
            detail="Cannot mark attendance for a future date"
        )

    # Check if employee exists
    employee = await db.employees.find_one({"employee_id": attendance.employee_id})
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    try:
        result = await db.attendance.insert_one({
            "employee_id": attendance.employee_id,
            "date": str(attendance.date),
            "status": attendance.status
        })

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Attendance already marked for this date"
        )

    created = await db.attendance.find_one({"_id": result.inserted_id})
    created["id"] = str(created["_id"])
    del created["_id"]

    return created


# Get Attendance
@router.get("/{employee_id}")
async def get_attendance(employee_id: str, date: str = None):

    # Check employee exists
    employee = await db.employees.find_one({"employee_id": employee_id})
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    query = {"employee_id": employee_id}

    if date:
        query["date"] = date

    records = []
    async for record in db.attendance.find(query):
        record["id"] = str(record["_id"])
        del record["_id"]
        records.append(record)

    return records


#Attendance Summary
@router.get("/summary/{employee_id}")
async def get_summary(employee_id: str):

    employee = await db.employees.find_one({"employee_id": employee_id})
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    total_present = await db.attendance.count_documents({
        "employee_id": employee_id,
        "status": "Present"
    })

    total_absent = await db.attendance.count_documents({
        "employee_id": employee_id,
        "status": "Absent"
    })

    return {
        "employee_id": employee_id,
        "total_present_days": total_present,
        "total_absent_days": total_absent
    }
