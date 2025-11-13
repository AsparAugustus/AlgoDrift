# Simple test to identify the specific hanging import
import time
import sys

start_time = time.time()
print("Starting import test...")

try:
    print("1. Importing Config...")
    from app.config import Config
    print(f"   Config imported in {time.time() - start_time:.2f}s")
    
    print("2. Importing HyperliquidAPI...")
    from app.hyperliquid.api import HyperliquidAPI
    print(f"   HyperliquidAPI imported in {time.time() - start_time:.2f}s")
    
    print("3. Importing strategies module...")
    from app.api import strategies
    print(f"   Strategies imported in {time.time() - start_time:.2f}s")
    
    print("4. Importing hyperliquid module...")
    from app.api import hyperliquid
    print(f"   Hyperliquid API imported in {time.time() - start_time:.2f}s")
    
    print("5. Creating app without routes...")
    from fastapi import FastAPI
    app = FastAPI()
    print(f"   App created in {time.time() - start_time:.2f}s")
    
    print("6. Adding router...")
    from fastapi import APIRouter
    api_router = APIRouter(prefix="/api")
    api_router.include_router(hyperliquid.router)
    print(f"   Router added in {time.time() - start_time:.2f}s")
    
    print("All imports successful!")
    
except Exception as e:
    print(f"Error at {time.time() - start_time:.2f}s: {e}")
    import traceback
    traceback.print_exc()