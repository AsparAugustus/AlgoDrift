from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging
from app.ai.strategy_generator import StrategyGenerator
from app.strategies.storage import StrategyStorage
from app.strategies.validation import validate_strategy_code

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/strategies", tags=["strategies"])

class StrategyCreate(BaseModel):
    name: str
    description: str
    code: str
    params: Dict

class StrategyNLCreate(BaseModel):
    description: str  # Natural language description of the strategy
    name: Optional[str] = None  # Optional name (will be generated if not provided)

class StrategyValidateRequest(BaseModel):
    code: str

# Initialize strategy storage
storage = StrategyStorage()

@router.get("/")
async def list_strategies() -> List[Dict]:
    """List all strategies"""
    try:
        strategies = storage.list_strategies()
        return strategies
    except Exception as e:
        logger.error(f"Error listing strategies: {e}")
        raise HTTPException(status_code=500, detail="Failed to list strategies")

@router.post("/", status_code=201)
async def create_strategy(strategy: StrategyCreate) -> Dict:
    """Create new strategy with provided code"""
    try:
        strategy_id = storage.save_strategy(
            name=strategy.name,
            code=strategy.code,
            params=strategy.params,
            description=strategy.description
        )
        
        return {
            'id': strategy_id,
            'name': strategy.name,
            'description': strategy.description,
            'code': strategy.code,
            'params': strategy.params
        }
    except Exception as e:
        logger.error(f"Error saving strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save strategy: {str(e)}")

@router.post("/from_natural_language", status_code=201)
async def create_strategy_from_nl(nl_strategy: StrategyNLCreate) -> Dict:
    """Create strategy from natural language description using Gemini AI"""
    try:
        generator = StrategyGenerator()
        result = generator.generate_strategy(nl_strategy.description)
        
        # If a name was provided, use it instead of the generated one
        if nl_strategy.name:
            result['name'] = nl_strategy.name
        
        # Save to database with the generated code
        strategy_id = storage.save_strategy(
            name=result['name'],
            code=result['code'],
            params=result.get('params', {}),
            description=result['description']
        )
        
        result['id'] = strategy_id
        
        return result
    except Exception as e:
        logger.error(f"Error generating strategy from NL: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate strategy: {str(e)}")

@router.get("/{strategy_id}")
async def get_strategy(strategy_id: str) -> Dict:
    """Get strategy details"""
    try:
        strategy = storage.load_strategy(strategy_id)
        if not strategy:
            raise HTTPException(status_code=404, detail="Strategy not found")
        return strategy
    except HTTPException:
        # Re-raise HTTP exceptions (like 404) as-is
        raise
    except Exception as e:
        logger.error(f"Error fetching strategy: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch strategy")

@router.put("/{strategy_id}")
async def update_strategy(strategy_id: str, strategy: StrategyCreate) -> Dict:
    """Update an existing strategy"""
    try:
        success = storage.update_strategy(
            strategy_id,
            name=strategy.name,
            code=strategy.code,
            parameters=strategy.params,
            description=strategy.description
        )
        if not success:
            raise HTTPException(status_code=404, detail="Strategy not found")
        
        updated_strategy = storage.load_strategy(strategy_id)
        return updated_strategy
    except HTTPException:
        # Re-raise HTTP exceptions (like 404) as-is
        raise
    except Exception as e:
        logger.error(f"Error updating strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update strategy: {str(e)}")

@router.post("/validate")
async def validate_strategy(request: StrategyValidateRequest) -> Dict:
    """Validate strategy code without saving it"""
    try:
        result = validate_strategy_code(request.code)
        return result
    except Exception as e:
        logger.error(f"Error validating strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to validate strategy: {str(e)}")

@router.delete("/{strategy_id}")
async def delete_strategy(strategy_id: str) -> Dict:
    """Delete a strategy"""
    try:
        success = storage.delete_strategy(strategy_id)
        if not success:
            raise HTTPException(status_code=404, detail="Strategy not found")
        return {"message": "Strategy deleted successfully"}
    except HTTPException:
        # Re-raise HTTP exceptions (like 404) as-is
        raise
    except Exception as e:
        logger.error(f"Error deleting strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete strategy: {str(e)}")