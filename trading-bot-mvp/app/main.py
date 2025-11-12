from fastapi import FastAPI, APIRouter
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.config import Config
from app.api import strategies, backtesting, trading, data, ai, strategy_validation, hyperliquid

# Configure logging
logging.basicConfig(
    level=getattr(logging, Config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Set up templates
templates = Jinja2Templates(directory="templates")

app = FastAPI(
    title="Trading Bot API",
    description="Algorithmic trading bot with NL strategy conversion",
    version="0.1.0",
    redirect_slashes=True
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # This allows credentials to be included in cross-origin requests
    # and ensures preflight requests are properly handled
)

# Create API router prefix
api_router = APIRouter(prefix="/api")

# Include API routers under /api prefix
api_router.include_router(strategies.router)
api_router.include_router(backtesting.router)
api_router.include_router(trading.router)
api_router.include_router(data.router)
api_router.include_router(ai.router)
api_router.include_router(strategy_validation.router)
api_router.include_router(hyperliquid.router)

# Include the API router
app.include_router(api_router)

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {'status': 'ok'}

from fastapi.responses import HTMLResponse

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve main dashboard"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/strategies", response_class=HTMLResponse)
async def strategies_page(request: Request):
    """Serve strategies page"""
    return templates.TemplateResponse("strategy-list.html", {"request": request})

@app.get("/backtest", response_class=HTMLResponse)
async def backtest_page(request: Request):
    """Serve backtest page"""
    return templates.TemplateResponse("backtest.html", {"request": request})

@app.get("/strategy-creator", response_class=HTMLResponse)
async def strategy_creator_page(request: Request):
    """Serve strategy creator page"""
    return templates.TemplateResponse("strategy-creator.html", {"request": request})

@app.get("/hyperliquid-test", response_class=HTMLResponse)
async def hyperliquid_test_page(request: Request):
    """Serve Hyperliquid test page"""
    return templates.TemplateResponse("hyperliquid-test.html", {"request": request})

# Catch-all route for other pages that should return dashboard
@app.get("/{full_path:path}", response_class=HTMLResponse)
async def catch_all(request: Request, full_path: str):
    """Catch-all route for SPA fallback"""
    # For API paths, return 404 to avoid template errors
    if full_path.startswith('api/'):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Not found")
    # For other paths like /trading or /data, return main dashboard
    return templates.TemplateResponse("dashboard.html", {"request": request})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)