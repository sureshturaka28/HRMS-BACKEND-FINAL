from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import employees

from app.routes import attendance

from app.database import create_indexes



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employees.router, prefix="/employees", tags=["Employees"])


app.include_router(attendance.router, prefix="/attendance", tags=["Attendance"])

@app.on_event("startup")
async def startup_db():
    await create_indexes()



@app.get("/")
def root():
    return {"message": "HRMS Lite API Running"}
