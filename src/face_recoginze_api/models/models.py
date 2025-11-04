from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlmodel import Field, Session, SQLModel, create_engine, select, func
from pgvector.sqlalchemy import Vector
from datetime import datetime, timezone
from typing import Optional

Base = declarative_base()

class FaceTemplate(SQLModel, table=True):
    __tablename__ = "face_templates"

    id: int = Field(primary_key=True)
    student_id: int | None = Field(default=None)
    image_path: str = Field(max_length=255, nullable=False)
    face_encoding: list[float] | None = Field(
        sa_column=Column(Vector(512)),
        default=None
    )
    is_primary: bool | None = Field(default=True)
    created_at: datetime | None = Field(
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            nullable=True
        )
    )
    updated_at: datetime | None = Field(
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=True
        )
    )

