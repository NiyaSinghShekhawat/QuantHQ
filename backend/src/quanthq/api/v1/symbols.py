from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from quanthq.api.schemas import SeedRequest, SeedResponse, SymbolResponse
from quanthq.data.symbol_service import SymbolService
from quanthq.database.models import Universe
from quanthq.database.session import get_db

router = APIRouter(prefix="/symbols", tags=["symbols"])


@router.get("", response_model=list[SymbolResponse])
def list_symbols(
    universe: Universe | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[SymbolResponse]:
    service = SymbolService(db)
    return service.list_symbols(universe=universe)


@router.post("/seed", response_model=SeedResponse)
def seed_symbols(request: SeedRequest, db: Session = Depends(get_db)) -> SeedResponse:
    service = SymbolService(db)
    count = service.seed_universe(request.universe)
    return SeedResponse(universe=request.universe, symbols_seeded=count)
