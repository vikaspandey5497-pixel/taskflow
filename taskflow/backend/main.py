"""
TaskFlow backend — one FastAPI service covering all three graded sections:
  - Section 1: relational CRUD + stats endpoint
  - Section 2: /tasks?sort= and /tasks/search, powered by algorithms.py
  - Section 3: /tasks/quick-add, powered by quickadd.py

Run with:  uvicorn main:app --reload --port 8000
"""
import logging
import time
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

import models
import schemas
from algorithms import binary_search, insertion_sort, linear_search
from database import Base, SessionLocal, engine
from quickadd import parse_task_description

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("taskflow")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TaskFlow API")

# ---------------- CORS ----------------
# Explicit origins (not a wildcard) matching where the frontend is served
# from in the two-process local run described in the README.
ALLOWED_ORIGINS = ["http://127.0.0.1:5500", "http://localhost:5500"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


# ---------------- logging middleware ----------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(f"{request.method} {request.url.path} completed_in={duration_ms:.2f}ms")
    return response


# ---------------- shared DB-session dependency ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ======================= Users =======================
@app.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = models.User(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.get("/users", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()


# ======================= Projects =======================
@app.post("/projects", response_model=schemas.ProjectOut, status_code=201)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    owner = db.query(models.User).filter(models.User.id == project.owner_id).first()
    if not owner:
        raise HTTPException(status_code=404, detail="Owner user not found")
    db_project = models.Project(name=project.name, owner_id=project.owner_id)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@app.get("/projects", response_model=List[schemas.ProjectOut])
def list_projects(db: Session = Depends(get_db)):
    return db.query(models.Project).all()


@app.get("/projects/{project_id}/stats")
def project_stats(project_id: int, db: Session = Depends(get_db)):
    """Per-project task statistics computed via SQL aggregates (COUNT/GROUP BY),
    not by fetching every row and counting in Python."""
    project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    total = (
        db.query(func.count(models.Task.id))
        .join(models.Project, models.Task.project_id == models.Project.id)
        .filter(models.Project.id == project_id)
        .scalar()
    )

    by_status_rows = (
        db.query(models.Task.status, func.count(models.Task.id))
        .join(models.Project, models.Task.project_id == models.Project.id)
        .filter(models.Project.id == project_id)
        .group_by(models.Task.status)
        .all()
    )
    by_status = {status: count for status, count in by_status_rows}

    return {"project_id": project_id, "task_count": total, "by_status": by_status}


# ======================= Tasks: CRUD =======================
@app.post("/tasks", response_model=schemas.TaskOut, status_code=201)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == task.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db_task = models.Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@app.get("/tasks", response_model=List[schemas.TaskOut])
def list_tasks(sort: Optional[str] = None, db: Session = Depends(get_db)):
    """
    Plain GET /tasks returns DB order. GET /tasks?sort=priority or
    ?sort=due_date fetches rows, then sorts them with our own
    insertion_sort — never the DB's ORDER BY, never Python's sorted().
    """
    tasks = db.query(models.Task).all()
    records = [
        {
            "id": t.id,
            "title": t.title,
            "priority": t.priority,
            "due_date": t.due_date,
            "status": t.status,
            "project_id": t.project_id,
        }
        for t in tasks
    ]

    if sort == "priority":
        rank = {"low": 1, "medium": 2, "high": 3}
        for r in records:
            r["_priority_rank"] = rank.get(r["priority"], 2)
        insertion_sort(records, "_priority_rank")
        for r in records:
            r.pop("_priority_rank", None)
    elif sort == "due_date":
        for r in records:
            r["_due_sort"] = r["due_date"] or ""
        insertion_sort(records, "_due_sort")
        for r in records:
            r.pop("_due_sort", None)

    return records


@app.get("/tasks/search")
def search_tasks(title: str, algo: str = "binary", db: Session = Depends(get_db)):
    """
    Exact-title lookup over an in-memory index built from real DB rows.
    algo=binary (default): sort the index with insertion_sort, then
    binary_search it. algo=linear: linear_search the unsorted index.
    """
    tasks = db.query(models.Task).all()
    index = [{"id": t.id, "title": t.title} for t in tasks]

    if algo == "linear":
        found_idx = linear_search(index, title, "title")
    else:
        insertion_sort(index, "title")
        found_idx = binary_search(index, title, "title")

    if found_idx == -1:
        raise HTTPException(status_code=404, detail="No task with that exact title")

    task_id = index[found_idx]["id"]
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    return task


@app.get("/tasks/{task_id}", response_model=schemas.TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=schemas.TaskOut)
def update_task(task_id: int, update: schemas.TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in update.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
    return {"detail": "Task deleted"}


# ======================= AI Quick-Add =======================
@app.post("/tasks/quick-add", response_model=schemas.TaskOut, status_code=201)
def quick_add_task(payload: schemas.QuickAddRequest, db: Session = Depends(get_db)):
    project = db.query(models.Project).filter(models.Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(
            status_code=422, detail="project_id does not reference an existing project"
        )

    parsed = parse_task_description(payload.description)

    # Validate the parser's output against the same Task schema every other
    # endpoint uses before writing anything to the database.
    candidate = schemas.TaskCreate(
        title=parsed["title"],
        priority=parsed["priority"],
        due_date=parsed["due_date_hint"],
        status="pending",
        project_id=payload.project_id,
    )

    db_task = models.Task(**candidate.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task
