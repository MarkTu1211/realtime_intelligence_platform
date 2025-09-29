from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import time
from contextlib import asynccontextmanager

from core.config import API_HOST, API_PORT, PLATFORM_MODE
from core.registry_loader import load_registry
from core.feature_engine import SlidingWindowFeatureEngine
from api.endpoints_features import router as features_router, init_features_router
from api.endpoints_replay import router as replay_router  
from api.endpoints_rag import get_rag_router

# Global feature engine
feature_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    global feature_engine
    
    print(f"Starting HKPC Platform in mode: {PLATFORM_MODE}")
    
    # Load feature definitions
    feature_defs = load_registry("feature_registry")
    print(f"Loaded {len(feature_defs)} feature definitions")
    
    # Initialize feature engine
    feature_engine = SlidingWindowFeatureEngine(feature_defs)
    
    # Initialize routers with dependencies
    init_features_router(feature_engine)
    
    print("Platform initialized successfully")
    yield
    
    print("Shutting down platform...")

# Create FastAPI app
app = FastAPI(
    title="HKPC Multi-Domain Real-Time Intelligence Platform",
    description="Unified event → feature/factor → simulation → RAG platform",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(features_router, prefix="/api", tags=["features"])
app.include_router(replay_router, prefix="/api", tags=["replay"])
app.include_router(get_rag_router(), prefix="/api/rag", tags=["rag"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "platform": "HKPC Multi-Domain Intelligence Platform",
        "version": "1.0.0",
        "mode": PLATFORM_MODE,
        "status": "running",
        "timestamp": int(time.time() * 1000),
        "endpoints": {
            "features": "/api/features/{domain}/{entity_id}",
            "ingest": "/api/ingest/simple",
            "rag": "/api/rag/query",
            "replay": "/api/replay/sample",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    global feature_engine
    
    health_status = {
        "status": "healthy",
        "timestamp": int(time.time() * 1000),
        "platform_mode": PLATFORM_MODE,
        "feature_engine": "initialized" if feature_engine else "not_initialized"
    }
    
    if feature_engine:
        stats = feature_engine.get_stats()
        health_status["engine_stats"] = stats
    
    return health_status

@app.get("/modes")
async def available_modes():
    """Get available platform modes"""
    return {
        "current_mode": PLATFORM_MODE,
        "available_modes": [
            "finance",
            "industrial", 
            "robotics",
            "energy",
            "security",
            "full"
        ],
        "mode_descriptions": {
            "finance": "Financial market data and factor analysis",
            "industrial": "Industrial IoT and predictive maintenance",
            "robotics": "Robot telemetry and navigation optimization", 
            "energy": "Microgrid and energy management",
            "security": "Security monitoring and threat detection",
            "full": "All domains enabled"
        }
    }

if __name__ == "__main__":
    print(f"Starting HKPC Platform API server...")
    print(f"Mode: {PLATFORM_MODE}")
    print(f"Access at: http://{API_HOST}:{API_PORT}")
    
    uvicorn.run(
        "api_gateway:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )