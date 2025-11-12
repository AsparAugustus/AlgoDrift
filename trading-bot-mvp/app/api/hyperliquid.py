from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import logging
from app.hyperliquid.api import HyperliquidAPI
from app.config import Config
import pandas as pd


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/hyperliquid", tags=["hyperliquid"])

# Global instance to store the Hyperliquid API object
hyperliquid_instances: Dict[bool, HyperliquidAPI] = {}

class PriceRequest(BaseModel):
    symbol: str
    testnet: bool = True

class OHLCVRequest(BaseModel):
    symbol: str
    timeframe: str = "1m"
    limit: int = 100
    testnet: bool = True

class OrderRequest(BaseModel):
    symbol: str
    side: str
    quantity: float
    order_type: str = "limit"
    price: Optional[float] = None
    testnet: bool = True

class PositionsRequest(BaseModel):
    testnet: bool = True

class BalanceRequest(BaseModel):
    testnet: bool = True

class ToggleTestnetRequest(BaseModel):
    testnet: bool

def get_hyperliquid_api(testnet: bool = True) -> HyperliquidAPI:
    """Get or create a Hyperliquid API instance for the specified network"""
    if testnet not in hyperliquid_instances:
        if testnet:
            # For testnet, prioritize Hype testnet keys, fallback to Hyperliquid keys if not available
            account_address = Config.HYPE_TESTNET_ACCOUNT_ADDRESS or Config.HYPERLIQUID_ACCOUNT_ADDRESS
            private_key = Config.HYPE_TESTNET_PRIVATE_KEY or Config.HYPERLIQUID_PRIVATE_KEY
        else:
            # For mainnet, use Hyperliquid keys
            account_address = Config.HYPERLIQUID_ACCOUNT_ADDRESS
            private_key = Config.HYPERLIQUID_PRIVATE_KEY
        
        if not account_address or not private_key:
            raise HTTPException(
                status_code=400, 
                detail="Account address and private key not configured in environment"
            )
        
        hyperliquid_instances[testnet] = HyperliquidAPI(
            account_address=account_address,
            private_key=private_key,
            testnet=testnet
        )
    
    return hyperliquid_instances[testnet]

@router.get("/config")
async def get_hyperliquid_config():
    """Get Hyperliquid configuration status"""
    has_account_address = Config.HYPERLIQUID_ACCOUNT_ADDRESS is not None
    has_private_key = Config.HYPERLIQUID_PRIVATE_KEY is not None
    has_testnet_account = Config.HYPE_TESTNET_ACCOUNT_ADDRESS is not None
    has_testnet_private = Config.HYPE_TESTNET_PRIVATE_KEY is not None
    
    return {
        "configured": has_account_address and has_private_key,
        "has_account_address": has_account_address,
        "has_private_key": has_private_key,
        "has_testnet_account": has_testnet_account,
        "has_testnet_private": has_testnet_private,
        "testnet_configured": has_testnet_account and has_testnet_private
    }

@router.post("/fetch-price")
async def fetch_price(request: PriceRequest):
    """Fetch current price for a symbol"""
    try:
        api = get_hyperliquid_api(request.testnet)
        price = api.fetch_price(request.symbol)
        return {
            "symbol": request.symbol,
            "price": price,
            "testnet": request.testnet
        }
    except Exception as e:
        logger.error(f"Error fetching price: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/fetch-ohlcv")
async def fetch_ohlcv(request: OHLCVRequest):
    """Fetch OHLCV data for a symbol"""
    try:
        api = get_hyperliquid_api(request.testnet)
        df = api.fetch_ohlcv(request.symbol, request.timeframe, request.limit)
        
        # Convert DataFrame to serializable format
        result = {
            "symbol": request.symbol,
            "timeframe": request.timeframe,
            "data": df.to_dict('records'),
            "testnet": request.testnet
        }
        return result
    except Exception as e:
        logger.error(f"Error fetching OHLCV: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/place-order")
async def place_order(request: OrderRequest):
    """Place an order"""
    # Validate order parameters first (outside the try block to avoid catching validation errors)
    if request.side.upper() not in ['BUY', 'SELL']:
        raise HTTPException(status_code=400, detail="Side must be BUY or SELL")

    if request.order_type.lower() == 'limit' and request.price is None:
        raise HTTPException(status_code=400, detail="Price required for limit orders")

    try:
        api = get_hyperliquid_api(request.testnet)

        result = api.place_order(
            symbol=request.symbol,
            side=request.side,
            quantity=request.quantity,
            order_type=request.order_type,
            price=request.price
        )

        return {
            "order_result": result,
            "testnet": request.testnet
        }
    except Exception as e:
        logger.error(f"Error placing order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/get-positions")
async def get_positions(request: PositionsRequest):
    """Get current positions"""
    try:
        api = get_hyperliquid_api(request.testnet)
        positions = api.get_positions()
        
        return {
            "positions": positions,
            "testnet": request.testnet
        }
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/get-balance")
async def get_balance(request: BalanceRequest):
    """Get account balance"""
    try:
        api = get_hyperliquid_api(request.testnet)
        balance = api.get_balance()
        
        return {
            "balance": balance,
            "testnet": request.testnet
        }
    except Exception as e:
        logger.error(f"Error getting balance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/toggle-testnet")
async def toggle_testnet(request: ToggleTestnetRequest):
    """Toggle between testnet and mainnet"""
    return {
        "testnet_enabled": request.testnet,
        "message": f"{'Testnet' if request.testnet else 'Mainnet'} mode enabled"
    }