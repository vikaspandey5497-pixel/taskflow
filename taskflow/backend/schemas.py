"""
Pydantic v2 request/response models.

TaskBase carries the Field constraint (priority restricted to a closed set)
and the custom validator (title must not be blank after trimming).
"""
from typing import Optional, Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


# ---------------- User ----------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr


class UserOut(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


# ---------------- Project ----------------
class ProjectCreate(BaseModel):
    name: str
    owner_id: int


class ProjectOut(BaseModel):
    id: int
    name: str
    owner_id: int

    class Config:
        from_attributes = True


# ---------------- Task ----------------
class TaskBase(BaseModel):
    title: str
    priority: Literal["low", "medium", "high"] = Field(default="medium")
    due_date: Optional[str] = None
    status: Optional[str] = "pending"
    project_id: int

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("title must not be blank")
        return v


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    due_date: Optional[str] = None
    status: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v):
        if v is not None and not v.strip():
            raise ValueError("title must not be blank")
        return v


class TaskOut(BaseModel):
    id: int
    title: str
    priority: str
    due_date: Optional[str] = None
    status: str
    project_id: int

    class Config:
        from_attributes = True


# ---------------- AI Quick-Add ----------------
class QuickAddRequest(BaseModel):
    description: str
    project_id: int

    @field_validator("description")
    @classmethod
    def description_not_blank(cls, v):
        if not v or not v.strip():
            raise ValueError("description must not be blank")
        return v
