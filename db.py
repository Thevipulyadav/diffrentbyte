from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3

app = FastAPI()

# Database connection
conn = sqlite3.connect("student.db", check_same_thread=False)
conn.row_factory = sqlite3.Row

# Create table
conn.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name VARCHAR(20),
    department VARCHAR(20),
    marks FLOAT
)
""")
conn.commit()


# Student data validation model
class Student(BaseModel):
    id: int = Field(gt=0)
    name: str = Field(min_length=1)
    department: str
    marks: float = Field(ge=0, le=100)


# CREATE - Add student
@app.post("/students", status_code=201)
def add_student(student: Student):

    row = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student.id,)
    ).fetchone()

    if row:
        raise HTTPException(
            status_code=409,
            detail="Student already exists"
        )

    conn.execute(
        "INSERT INTO students VALUES (?, ?, ?, ?)",
        (student.id, student.name, student.department, student.marks)
    )

    conn.commit()

    return {"message": "Student added"}


# READ ALL - Get all students
@app.get("/students")
def get_students():

    rows = conn.execute(
        "SELECT * FROM students"
    ).fetchall()

    return [dict(row) for row in rows]


# READ ONE - Get one student
@app.get("/students/{id}")
def get_student(id: int):

    row = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return dict(row)


# UPDATE - Update student
@app.put("/students/{id}")
def update_student(id: int, student: Student):

    if id != student.id:
        raise HTTPException(
            status_code=400,
            detail="ID mismatch"
        )

    row = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    conn.execute(
        "UPDATE students SET name=?, department=?, marks=? WHERE id=?",
        (student.name, student.department, student.marks, id)
    )

    conn.commit()

    return {"message": "Student updated"}


# DELETE - Delete student
@app.delete("/students/{id}")
def delete_student(id: int):

    row = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (id,)
    ).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (id,)
    )

    conn.commit()

    return {"message": "Student deleted"}