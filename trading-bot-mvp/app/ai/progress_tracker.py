"""
Progress tracking for strategy creation
"""
import time
import threading
from typing import Callable, Optional
import logging

logger = logging.getLogger(__name__)

class ProgressTracker:
    """Track and report progress for long-running strategy operations"""
    
    def __init__(self, callback: Optional[Callable[[str, float], None]] = None):
        self.callback = callback
        self.start_time = time.time()
        self.current_stage = ""
        self.progress = 0.0
        self.completed = False
        self._lock = threading.Lock()
    
    def update(self, stage: str, progress: float, message: str = ""):
        """Update progress with stage and percentage"""
        with self._lock:
            self.current_stage = stage
            self.progress = progress
            
            if self.callback:
                try:
                    self.callback(stage, progress, message)
                except Exception as e:
                    logger.debug(f"Progress callback error: {e}")
    
    def complete(self):
        """Mark progress as complete"""
        with self._lock:
            self.completed = True
            self.progress = 100.0
            if self.callback:
                try:
                    self.callback("Completed", 100.0, "Strategy generation complete")
                except Exception as e:
                    logger.debug(f"Progress callback error: {e}")

def default_progress_callback(stage: str, progress: float, message: str = ""):
    """Default callback that shows subtle progress"""
    if "Completed" in stage and progress == 100.0:
        print(f"\r✅ {stage}: {message}                    ")  # Clear line with success
    else:
        # Show progress in a subtle way using carriage return to update same line
        status_str = f"⏳ {progress:.1f}% - {stage}"
        if message:
            status_str += f": {message}"
        # Pad with spaces to clear any previous longer messages
        print(f"\r{status_str:<60}", end='', flush=True)