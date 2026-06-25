from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from quanthq.api.schemas import (
    CandleResponse,
    CandlesQueryResponse,
    IngestionRunResponse,
    IngestRequest,
    IngestResponse,
    IngestResultResponse,
)
from quanthq.core.exceptions import QuantHQError, SymbolNotFoundError
from quanthq.data.ingestion_service import IngestionService
from quanthq.database.models import Timeframe
from quanthq.database.session import get_db

router = APIRouter(prefix="/data", tags=["data"])


@router.post("/ingest", response_model=IngestResponse)
def ingest_data(request: IngestRequest, db: Session = Depends(get_db)) -> IngestResponse:
    service = IngestionService(db)
    results = []

    try:
        if request.tickers:
            for ticker in request.tickers:
                result = service.ingest_symbol(
                    ticker, request.timeframe, request.start, request.end
                )
                results.append(
                    IngestResultResponse(
                        symbol=result.symbol,
                        timeframe=result.timeframe,
                        status=result.status,
                        rows_inserted=result.rows_inserted,
                        error_message=result.error_message,
                    )
                )
        elif request.universe:
            raw_results = service.ingest_universe(
                request.universe, request.timeframe, request.start, request.end
            )
            results = [
                IngestResultResponse(
                    symbol=r.symbol,
                    timeframe=r.timeframe,
                    status=r.status,
                    rows_inserted=r.rows_inserted,
                    error_message=r.error_message,
                )
                for r in raw_results
            ]
        else:
            raise HTTPException(
                status_code=400, detail="Either tickers or universe must be provided"
            )
    except QuantHQError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return IngestResponse(results=results)


@router.get("/candles", response_model=CandlesQueryResponse)
def get_candles(
    symbol: str = Query(..., description="Ticker symbol e.g. RELIANCE"),
    timeframe: Timeframe = Query(...),
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
) -> CandlesQueryResponse:
    service = IngestionService(db)
    try:
        candles = service.get_candles(symbol, timeframe, start, end)
    except SymbolNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return CandlesQueryResponse(
        symbol=symbol,
        timeframe=timeframe,
        candles=[CandleResponse.model_validate(c) for c in candles],
    )


@router.get("/ingestion-runs", response_model=list[IngestionRunResponse])
def list_ingestion_runs(
    symbol: str | None = Query(default=None),
    timeframe: Timeframe | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[IngestionRunResponse]:
    service = IngestionService(db)
    try:
        runs = service.list_ingestion_runs(symbol, timeframe, limit)
    except SymbolNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return [IngestionRunResponse.model_validate(r) for r in runs]
