from fastapi import APIRouter, HTTPException
from app.database import db
from app.schemas import EmployeeCreate
from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError

router = APIRouter()


# Create Employee
@router.post("/", status_code=201)
async def create_employee(employee: EmployeeCreate):
    try:
        result = await db.employees.insert_one(employee.dict())
        created_employee = await db.employees.find_one({"_id": result.inserted_id})

        created_employee["id"] = str(created_employee["_id"])
        del created_employee["_id"]

        return created_employee

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Employee with this ID or email already exists"
        )


#Get All Employees
@router.get("/")
async def get_employees():
    employees = []

    async for emp in db.employees.find():
        emp["id"] = str(emp["_id"])
        del emp["_id"]
        employees.append(emp)

    return employees


#Get Single Employee by employee_id
@router.get("/{employee_id}")
async def get_employee(employee_id: str):
    employee = await db.employees.find_one({"employee_id": employee_id})

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    employee["id"] = str(employee["_id"])
    del employee["_id"]

    return employee


#Delete Employee (with cascade delete)
@router.delete("/{id}")
async def delete_employee(id: str):
    try:
        employee = await db.employees.find_one({"_id": ObjectId(id)})
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid employee ID")

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

   
    await db.employees.delete_one({"_id": ObjectId(id)})

   
    await db.attendance.delete_many({
        "employee_id": employee["employee_id"]
    })

    return {"message": "Employee and related attendance deleted successfully"}
