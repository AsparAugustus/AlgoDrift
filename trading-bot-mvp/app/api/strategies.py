from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional
import logging
import uuid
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

from fastapi import BackgroundTasks

# For immediate response without waiting for AI processing
import threading
import time

def run_nl_strategy_generation_task(description: str, strategy_name: Optional[str] = None):
    """Background task function to run natural language strategy generation"""
    try:
        generator = StrategyGenerator()
        result = generator.generate_strategy(description, show_progress=False)

        # If a name was provided, use it instead of the generated one
        if strategy_name:
            result['name'] = strategy_name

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
        logger.error(f"Natural language strategy generation background task error: {e}")
        raise

def async_nl_strategy_generation(description: str, strategy_name: Optional[str] = None):
    """Run strategy generation in a separate thread to ensure immediate return"""
    def run_in_thread():
        try:
            run_nl_strategy_generation_task(description, strategy_name)
        except Exception as e:
            logger.error(f"Async strategy generation thread error: {e}")

    thread = threading.Thread(target=run_in_thread)
    thread.daemon = True  # Ensure thread doesn't block application shutdown
    thread.start()
    return f"async_task_{thread.ident}"

@router.post("/from_natural_language", status_code=201)
async def create_strategy_from_nl(nl_strategy: StrategyNLCreate) -> Dict:
    """Create strategy from natural language description using AI with immediate response"""
    # Create a task ID for the strategy generation
    import uuid
    task_id = f"nl_gen_{uuid.uuid4().hex[:12]}"
    
    # Run the AI strategy generation in a separate thread to ensure immediate return
    async_nl_strategy_generation(nl_strategy.description, nl_strategy.name)
    
    # Return immediately without waiting for AI processing
    return {
        "id": task_id,
        "name": nl_strategy.name or "Strategy Generation Task", 
        "description": nl_strategy.description,
        "status": "initiated",
        "message": "Strategy generation initiated in background"
    }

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