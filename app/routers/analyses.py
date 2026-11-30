"""Endpoints for analyses (measurements of a sample)."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from .samples import get_sample_or_404

router = APIRouter(tags=["analyses"])


@router.post(
    "/samples/{sample_id}/analyses",
    response_model=schemas.AnalysisOut,
    status_code=201,
)
def add_analysis(
    sample_id: int, data: schemas.AnalysisCreate, db: Session = Depends(get_db)
):
    sample = get_sample_or_404(db, sample_id)

    if sample.status == models.SampleStatus.rejected:
        raise HTTPException(
            status_code=409, detail="Cannot add analyses to a rejected sample"
        )

    analysis = models.Analysis(sample_id=sample.id, **data.model_dump())
    db.add(analysis)

    # Business rule: a new analysis means the sample is being worked on again.
    if sample.status in (models.SampleStatus.received, models.SampleStatus.done):
        sample.status = models.SampleStatus.in_progress

    db.commit()
    db.refresh(analysis)
    return analysis


@router.get(
    "/samples/{sample_id}/analyses", response_model=list[schemas.AnalysisOut]
)
def list_analyses(sample_id: int, db: Session = Depends(get_db)):
    get_sample_or_404(db, sample_id)  # 404 if the sample does not exist
    query = (
        select(models.Analysis)
        .where(models.Analysis.sample_id == sample_id)
        .order_by(models.Analysis.id)
    )
    return db.scalars(query).all()


@router.put("/analyses/{analysis_id}/result", response_model=schemas.AnalysisOut)
def set_result(
    analysis_id: int, data: schemas.AnalysisResult, db: Session = Depends(get_db)
):
    analysis = db.get(models.Analysis, analysis_id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    if analysis.status == models.AnalysisStatus.completed:
        raise HTTPException(status_code=409, detail="Result is already set")

    analysis.result_value = data.result_value
    analysis.status = models.AnalysisStatus.completed
    analysis.performed_at = models.utcnow()

    # Business rule: when ALL analyses of a sample are completed, the sample is done.
    sample = analysis.sample
    if all(a.status == models.AnalysisStatus.completed for a in sample.analyses):
        sample.status = models.SampleStatus.done

    db.commit()
    db.refresh(analysis)
    return analysis
