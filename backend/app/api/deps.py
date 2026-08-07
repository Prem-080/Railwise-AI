"""Shared FastAPI dependencies."""

from typing import Annotated

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db

DbDep = Annotated[Session, Depends(get_db)]


def get_rake_or_404(db: Session, rake_id: str):
    from app.models.rake import Rake

    rake = db.get(Rake, rake_id)
    if rake is None:
        raise HTTPException(status_code=404, detail=f"Rake {rake_id} not found")
    return rake
