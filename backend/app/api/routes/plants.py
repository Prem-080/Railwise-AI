"""Plant endpoints — destination yards receiving the rakes."""

from fastapi import APIRouter

from app.api.deps import DbDep
from app.models.plant import Plant
from app.schemas.plant import PlantOut

router = APIRouter(prefix="/plants", tags=["plants"])


@router.get("", response_model=list[PlantOut])
def get_plants(db: DbDep):
    return db.query(Plant).order_by(Plant.name).all()
