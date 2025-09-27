from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import sqlite3
import os

DB_PATH = os.path.join(os.getcwd(), "employees.db")

app = FastAPI(title="Employees CRUD API")


def get_conn() -> sqlite3.Connection:
    if not os.path.exists(DB_PATH):
        raise RuntimeError(f"DB not found at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


class EmployeeIn(BaseModel):
    name: str = Field(min_length=1)
    department_id: Optional[int] = None
    salary: Optional[float] = None
    hire_date: Optional[str] = None


class Employee(EmployeeIn):
    id: int


@app.get("/employees", response_model=List[Employee])
def list_employees():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, department_id, salary, hire_date FROM employees ORDER BY id"
        ).fetchall()
        return [dict(r) for r in rows]


@app.get("/employees/{emp_id}", response_model=Employee)
def get_employee(emp_id: int):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, name, department_id, salary, hire_date FROM employees WHERE id = ?",
            (emp_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Employee not found")
        return dict(row)


@app.post("/employees", response_model=Employee, status_code=201)
def create_employee(emp: EmployeeIn):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO employees (name, department_id, salary, hire_date) VALUES (?, ?, ?, ?)",
            (emp.name, emp.department_id, emp.salary, emp.hire_date),
        )
        new_id = cur.lastrowid
        row = conn.execute(
            "SELECT id, name, department_id, salary, hire_date FROM employees WHERE id = ?",
            (new_id,),
        ).fetchone()
        return dict(row)


@app.put("/employees/{emp_id}", response_model=Employee)
def update_employee(emp_id: int, emp: EmployeeIn):
    with get_conn() as conn:
        exists = conn.execute("SELECT 1 FROM employees WHERE id = ?", (emp_id,)).fetchone()
        if not exists:
            raise HTTPException(status_code=404, detail="Employee not found")
        conn.execute(
            "UPDATE employees SET name = ?, department_id = ?, salary = ?, hire_date = ? WHERE id = ?",
            (emp.name, emp.department_id, emp.salary, emp.hire_date, emp_id),
        )
        row = conn.execute(
            "SELECT id, name, department_id, salary, hire_date FROM employees WHERE id = ?",
            (emp_id,),
        ).fetchone()
        return dict(row)


@app.delete("/employees/{emp_id}", status_code=204)
def delete_employee(emp_id: int):
    with get_conn() as conn:
        res = conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Employee not found")
        return


# Minimal UI
STATIC_DIR = os.path.join(os.getcwd(), "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index():
    index_path = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=500, detail="UI not found. Create static/index.html")
    return FileResponse(index_path)


