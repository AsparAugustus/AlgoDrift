from app.database import Database
from app.config import Config
from app.strategies.validation import validate_strategy_code
from typing import List, Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)

class StrategyStorage:
    """Manage strategy persistence"""

    def __init__(self, db=None):
        if db is None:
            self.db = Database(Config.DATABASE_URL)
            self.db.init()
        else:
            self.db = db

    def save_strategy(
        self,
        name: str,
        code: str,
        params: Dict,
        description: str = None,
        strategy_id: str = None,
        validate: bool = True
    ) -> str:
        """Save strategy to database"""
        if validate:
            # Validate the strategy code before saving
            validation_result = validate_strategy_code(code)
            if not validation_result['overall_valid']:
                error_msg = ""
                details = []
                
                if not validation_result['syntax_valid']:
                    error_msg = f"Syntax validation failed: {validation_result['syntax_error']}"
                    details.append(f"Syntax error: {validation_result['syntax_error']}")
                if not validation_result['execution_valid']:
                    execution_error = validation_result['execution_error']
                    error_msg = f"Execution validation failed: {execution_error}"
                    details.append(f"Execution error: {execution_error}")
                
                # Include additional information to help debug
                details.append(f"Code validation result: {validation_result}")
                
                detailed_msg = f"Strategy '{name}' failed validation: {error_msg}"
                if details:
                    detailed_msg += f" | Debug details: {'; '.join(details)}"

                logger.error(f"Strategy {name} failed validation: {detailed_msg}")
                raise ValueError(detailed_msg)

        return self.db.insert_strategy(
            name=name,
            code=code,
            parameters=params,
            description=description,
            strategy_id=strategy_id
        )

    def load_strategy(self, strategy_id: str) -> Optional[Dict]:
        """Load strategy from database"""
        return self.db.get_strategy(strategy_id)

    def list_strategies(self) -> List[Dict]:
        """List all strategies"""
        return self.db.list_strategies()

    def delete_strategy(self, strategy_id: str) -> bool:
        """Delete strategy"""
        logger.info(f"Deleting strategy: {strategy_id}")
        return self.db.delete_strategy(strategy_id)

    def update_strategy(self, strategy_id: str, **kwargs) -> bool:
        """Update strategy"""
        return self.db.update_strategy(strategy_id, **kwargs)

    def validate_strategy_code(self, code: str) -> bool:
        """Basic syntax validation of strategy code"""
        try:
            compile(code, '<string>', 'exec')
            return True
        except SyntaxError as e:
            logger.error(f"Invalid strategy code: {e}")
            return False

    def validate_strategy_full(self, code: str) -> Dict[str, Any]:
        """Full validation of strategy code including execution test"""
        return validate_strategy_code(code)