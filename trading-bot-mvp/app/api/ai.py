from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import logging
import uuid
from app.ai.strategy_generator import StrategyGenerator
from app.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["ai"])

class GenerateStrategyRequest(BaseModel):
    description: str

class GenerateStrategyResponse(BaseModel):
    task_id: str
    message: str

@router.post("/generate-strategy", response_model=GenerateStrategyResponse)
async def generate_strategy_async(request: GenerateStrategyRequest):
    """Initiate strategy generation with progress tracking"""
    try:
        # Create a unique task ID
        task_id = f"strategy_gen_{uuid.uuid4().hex[:12]}"
        
        # Start the generation in the same process but with progress tracking
        generator = StrategyGenerator()
        
        try:
            # Run the generation with progress tracking
            result = generator.generate_strategy_with_progress(request.description, task_id)
            # Store result in tracker
            tracker = ProgressTracker.get_tracker(task_id)
            if tracker:
                tracker.complete(result)
        except Exception as e:
            logger.error(f"Strategy generation error: {e}")
            tracker = ProgressTracker.get_tracker(task_id)
            if tracker:
                tracker.fail(str(e))
            raise
        
        return GenerateStrategyResponse(
            task_id=task_id,
            message="Strategy generation initiated"
        )
    except Exception as e:
        logger.error(f"Strategy generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to initiate strategy generation: {str(e)}")

class ProgressStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: float
    stage: str
    message: str
    result: Any = None
    error: str = None

@router.get("/strategy-generation-progress/{task_id}", response_model=ProgressStatusResponse)
async def get_strategy_generation_progress(task_id: str):
    """Get progress of strategy generation"""
    try:
        tracker = ProgressTracker.get_tracker(task_id)
        
        if not tracker:
            raise HTTPException(status_code=404, detail="Task not found")
        
        status = tracker.get_status()
        
        return ProgressStatusResponse(
            task_id=task_id,
            status=status['status'],
            progress=status['progress'],
            stage=status['stage'],
            message=status['message'],
            result=status['result'],
            error=status['error']
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Progress status error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get progress status: {str(e)}")