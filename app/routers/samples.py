"""Endpoints for samples."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/samples", tags=["samples"])


def get_sample_or_404(db: Session, sample_id: int) -> models.Sample:
    sample = db.get(models.Sample, sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.post("", response_model=schemas.SampleOut, status_code=201)
def create_sample(data: schemas.SampleCreate, db: Session = Depends(get_db)):
    already_exists = db.scalar(
        select(models.Sample).where(models.Sample.code == data.code)
    )
    if already_exists:
        raise HTTPException(status_code=409, detail="Sample with this code already exists")

    sample = models.Sample(**data.model_dump())
    db.add(sample)
    db.commit()
    db.refresh(sample)
    return sample


@router.get("", response_model=list[schemas.SampleOut])
def list_samples(
    status: models.SampleStatus | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = select(models.Sample).order_by(models.Sample.id)
    if status is not None:
        query = query.where(models.Sample.status == status)
    return db.scalars(query.limit(limit).offset(offset)).all()


@router.get("/{sample_id}", response_model=schemas.SampleOut)
def get_sample(sample_id: int, db: Session = Depends(get_db)):
    return get_sample_or_404(db, sample_id)


@router.patch("/{sample_id}", response_model=schemas.SampleOut)
def update_sample(
    sample_id: int, data: schemas.SampleUpdate, db: Session = Depends(get_db)
):
    sample = get_sample_or_404(db, sample_id)
    # exclude_unset=True -> only the fields the client really sent
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(sample, field, value)
    db.commit()
    db.refresh(sample)
    return sample


@router.delete("/{sample_id}", status_code=204)
def delete_sample(sample_id: int, db: Session = Depends(get_db)):
    sample = get_sample_or_404(db, sample_id)
    db.delete(sample)  # its analyses are deleted by the cascade
    db.commit()
