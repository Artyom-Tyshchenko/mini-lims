"""Pydantic schemas: what the API accepts and what it returns."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .models import AnalysisStatus, SampleStatus


# ---------- Samples ----------
class SampleCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50, examples=["S-2026-001"])
    name: str = Field(min_length=1, max_length=200, examples=["Tap water, building 2"])
    material: str = Field(min_length=1, max_length=100, examples=["water"])
    notes: str | None = None


class SampleUpdate(BaseModel):
    # Every field is optional: PATCH changes only what was sent.
    name: str | None = Field(default=None, min_length=1, max_length=200)
    material: str | None = Field(default=None, min_length=1, max_length=100)
    status: SampleStatus | None = None
    notes: str | None = None


class SampleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # allows reading from ORM objects

    id: int
    code: str
    name: str
    material: str
    status: SampleStatus
    notes: str | None
    received_at: datetime


# ---------- Analyses ----------
class AnalysisCreate(BaseModel):
    method: str = Field(min_length=1, max_length=100, examples=["HPLC"])
    analyte: str = Field(min_length=1, max_length=100, examples=["Caffeine"])
    unit: str = Field(min_length=1, max_length=20, examples=["mg/L"])


class AnalysisResult(BaseModel):
    result_value: float = Field(examples=[12.5])


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sample_id: int
    method: str
    analyte: str
    unit: str
    result_value: float | None
    status: AnalysisStatus
    performed_at: datetime | None
