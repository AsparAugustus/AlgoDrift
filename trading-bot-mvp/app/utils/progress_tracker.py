"""
Progress tracking service for long-running operations
"""
import time
import uuid
from typing import Dict, Any, Callable, Optional
from enum import Enum
from threading import Lock

class ProgressStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class ProgressTracker:
    """Track progress for long-running operations"""
    
    _instances: Dict[str, 'ProgressTracker'] = {}
    _lock = Lock()
    
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.status = ProgressStatus.PENDING
        self.progress = 0.0
        self.message = "Initialization"
        self.stage = "Starting"
        self.result = None
        self.error = None
        self.created_at = time.time()
        self.updated_at = time.time()
        
        # Register this instance
        with ProgressTracker._lock:
            ProgressTracker._instances[self.task_id] = self
    
    def update(self, stage: str, progress: float, message: str = ""):
        """Update progress"""
        self.stage = stage
        self.progress = progress
        self.message = message
        self.status = ProgressStatus.IN_PROGRESS
        self.updated_at = time.time()
    
    def complete(self, result: Any = None):
        """Mark as completed"""
        self.status = ProgressStatus.COMPLETED
        self.progress = 100.0
        self.result = result
        self.updated_at = time.time()
    
    def fail(self, error: str):
        """Mark as failed"""
        self.status = ProgressStatus.FAILED
        self.error = error
        self.updated_at = time.time()
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status"""
        return {
            'task_id': self.task_id,
            'status': self.status.value,
            'progress': self.progress,
            'stage': self.stage,
            'message': self.message,
            'error': self.error,
            'result': self.result,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def get_tracker(cls, task_id: str) -> Optional['ProgressTracker']:
        """Get tracker for a task"""
        return cls._instances.get(task_id)
    
    @classmethod
    def cleanup_old_tasks(cls):
        """Remove old completed tasks to prevent memory buildup"""
        current_time = time.time()
        with cls._lock:
            old_tasks = [tid for tid, tracker in cls._instances.items() 
                         if (tracker.status in [ProgressStatus.COMPLETED, ProgressStatus.FAILED] 
                             and current_time - tracker.updated_at > 300)]  # 5 minutes
            for tid in old_tasks:
                del cls._instances[tid]


def create_progress_callback(task_id: str) -> Callable[[str, float, str], None]:
    """Create a progress callback function for a specific task"""
    def callback(stage: str, progress: float, message: str = ""):
        tracker = ProgressTracker.get_tracker(task_id)
        if tracker:
            tracker.update(stage, progress, message)
    return callback