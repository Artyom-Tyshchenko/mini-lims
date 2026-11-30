"""Database tables (SQLAlchemy models)."""
import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class SampleStatus(str, enum.Enum):
    received = "received"        # sample arrived at the lab
    in_progress = "in_progress"  # at least one analysis is planned
    done = "done"                # all analyses are completed
    rejected = "rejected"        # sample is not suitable (bad quality, etc.)


class AnalysisStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Sample(Base):
    __tablename__ = "samples"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(200))
    material: Mapped[str] = mapped_column(String(100))
    status: Mapped[SampleStatus] = mapped_column(
        Enum(SampleStatus, native_enum=False), default=SampleStatus.received
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    # One sample -> many analyses. If a sample is deleted, its analyses are deleted too.
    analyses: Mapped[list["Analysis"]] = relationship(
        back_populates="sample", cascade="all, delete-orphan"
    )


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    sample_id: Mapped[int] = mapped_column(ForeignKey("samples.id"), index=True)
    method: Mapped[str] = mapped_column(String(100))   # e.g. "HPLC"
    analyte: Mapped[str] = mapped_column(String(100))  # what we measure, e.g. "Caffeine"
    unit: Mapped[str] = mapped_column(String(20))      # e.g. "mg/L"
    result_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    status: Mapped[AnalysisStatus] = mapped_column(
        Enum(AnalysisStatus, native_enum=False), default=AnalysisStatus.pending
    )
    performed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    sample: Mapped["Sample"] = relationship(back_populates="analyses")
