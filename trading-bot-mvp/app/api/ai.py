from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Dict, Any
import logging
import uuid
from app.ai.strategy_generator import StrategyGenerator
from app.utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["ai"])

def run_strategy_generation_task(description: str, task_id: str):
    """Background task function to run strategy generation"""
    try:
        # We need to update the tracker as the strategy generation proceeds
        # Since generate_strategy_with_progress should already handle this internally
        # through the progress callback system, just make sure it's called properly
        generator = StrategyGenerator()
        result = generator.generate_strategy_with_progress(description, task_id)
        
        # Store result in tracker
        tracker = ProgressTracker.get_tracker(task_id)
        if tracker:
            tracker.complete(result)
        else:
            # If tracker doesn't exist, create a new one to store the result
            tracker = ProgressTracker(task_id=task_id)
            tracker.complete(result)
            
    except Exception as e:
        logger.error(f"Strategy generation background task error: {e}")
        tracker = ProgressTracker.get_tracker(task_id)
        if tracker:
            tracker.fail(str(e))
        else:
            # If tracker doesn't exist, create a new one to store the error
            new_tracker = ProgressTracker(task_id=task_id)
            new_tracker.fail(str(e))

class GenerateStrategyRequest(BaseModel):
    description: str

class GenerateStrategyResponse(BaseModel):
    task_id: str
    message: str

import threading

def async_strategy_generation(description: str, task_id: str):
    """Run strategy generation in a separate thread to ensure immediate return"""
    def run_in_thread():
        try:
            run_strategy_generation_task(description, task_id)
        except Exception as e:
            logger.error(f"Async strategy generation thread error: {e}")

    thread = threading.Thread(target=run_in_thread)
    thread.daemon = True  # Ensure thread doesn't block application shutdown
    thread.start()
    return f"async_task_{thread.ident}"

@router.post("/generate-strategy", response_model=GenerateStrategyResponse)
async def generate_strategy_async(request: GenerateStrategyRequest):
    """Initiate strategy generation with immediate response"""
    try:
        # Create a unique task ID
        task_id = f"strategy_gen_{uuid.uuid4().hex[:12]}"

        # Run the AI generation in a separate thread to ensure immediate return
        async_strategy_generation(request.description, task_id)

        return GenerateStrategyResponse(
            task_id=task_id,
            message="Strategy generation initiated in background"
        )
    except Exception as e:
        logger.error(f"Strategy generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to initiate strategy generation: {str(e)}")

from typing import Optional, Any

class ProgressStatusResponse(BaseModel):
    task_id: str
    status: str
    progress: float
    stage: str
    message: str
    result: Optional[Any] = None
    error: Optional[str] = None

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