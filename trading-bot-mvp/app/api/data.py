from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List
from app.data.fetcher import DataFetcher
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/data", tags=["data"])

class OHLCVRequest(BaseModel):
    symbol: str
    timeframe: str
    limit: int = 100

@router.post("/ohlcv")
async def get_ohlcv(request: OHLCVRequest) -> List:
    """Get OHLCV data for a symbol"""
    try:
        fetcher = DataFetcher()
        df = fetcher.get_ohlcv(request.symbol, request.timeframe, request.limit)
        # Convert DataFrame to list of lists for JSON serialization
        result = df.to_dict('records')
        return result
    except Exception as e:
        logger.error(f"Data fetch error: {e}")
        raise HTTPException(status_code=400, detail=str(e))