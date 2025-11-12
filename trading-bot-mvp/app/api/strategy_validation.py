from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import logging
from app.strategies.manual_validator import StrategyValidatorService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/strategy-validation", tags=["strategy-validation"])

class ValidateStrategyRequest(BaseModel):
    code: str

class FixStrategyRequest(BaseModel):
    code: str

class ValidateStrategyResponse(BaseModel):
    is_valid: bool
    issues: List[str]
    suggestions: List[str]
    validation_result: Dict[str, Any]
    gemini_analysis: Optional[str] = None

@router.post("/validate", response_model=ValidateStrategyResponse)
async def validate_strategy_manually(request: ValidateStrategyRequest):
    """Manually validate a strategy and provide detailed feedback"""
    try:
        validator = StrategyValidatorService()
        result = validator.validate_strategy_manually(request.code)
        
        # Get Gemini analysis if there are issues
        gemini_analysis = None
        if result['issues']:
            gemini_analysis = validator.analyze_with_gemini(request.code, result['issues'])
        
        response = ValidateStrategyResponse(
            is_valid=result['is_valid'],
            issues=result['issues'],
            suggestions=result['suggestions'],
            validation_result=result['validation_result'],
            gemini_analysis=gemini_analysis
        )
        
        return response
    except Exception as e:
        logger.error(f"Error in manual validation: {e}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


# For backward compatibility with existing code
@router.post("/strategies/validate", response_model=Dict[str, Any])
async def validate_strategy(request: ValidateStrategyRequest):
    """Validate strategy for backward compatibility"""
    try:
        validator = StrategyValidatorService()
        validation_result = validator.validate_strategy_manually(request.code)
        
        # Return in the old format for backward compatibility
        has_issues = len(validation_result['issues']) > 0
        overall_valid = validation_result['is_valid'] and not has_issues
        syntax_valid = validation_result['validation_result']['syntax_valid'] if validation_result['validation_result'] else True
        execution_valid = validation_result['validation_result']['execution_valid'] if validation_result['validation_result'] else True
        
        # Get error messages if validation failed
        syntax_error = validation_result['validation_result']['syntax_error'] if validation_result['validation_result'] and not validation_result['validation_result']['syntax_valid'] else None
        execution_error = validation_result['validation_result']['execution_error'] if validation_result['validation_result'] and not validation_result['validation_result']['execution_valid'] else None
        
        return {
            'overall_valid': overall_valid,
            'syntax_valid': syntax_valid,
            'execution_valid': execution_valid,
            'syntax_error': syntax_error,
            'execution_error': execution_error,
            
            # Also include the enhanced information for the new validator
            'is_valid': validation_result['is_valid'],
            'issues': validation_result['issues'],
            'suggestions': validation_result['suggestions'],
            'gemini_analysis': validation_result['gemini_analysis']
        }
    except Exception as e:
        logger.error(f"Error in validation: {e}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")

@router.post("/fix", response_model=Dict[str, Any])
async def fix_strategy_code(request: FixStrategyRequest):
    """Attempt to fix common issues in strategy code"""
    try:
        validator = StrategyValidatorService()
        fixed_code = validator.fix_common_issues(request.code)
        
        # Re-validate the fixed code
        validation_result = validator.validate_strategy_manually(fixed_code)
        
        return {
            'original_code': request.code,
            'fixed_code': fixed_code,
            'validation_after_fix': validation_result
        }
    except Exception as e:
        logger.error(f"Error fixing strategy: {e}")
        raise HTTPException(status_code=500, detail=f"Fix failed: {str(e)}")