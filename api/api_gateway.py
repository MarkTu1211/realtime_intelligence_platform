from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import time
from contextlib import asynccontextmanager

# Import routers
from api.endpoints_features import router as features_router
from api.endpoints_replay import router as replay_router
from api.endpoints_backtest import router as backtest_router
from rag.rag_service import router as rag_router

# Import core components
from core.config import API_HOST, API_PORT, PLATFORM_MODE

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print(f"🚀 Starting Real-time Intelligence Platform in {PLATFORM_MODE} mode")
    print(f"📊 Feature Registry loading...")
    print(f"🔧 Platform ready at http://{API_HOST}:{API_PORT}")
    yield
    # Shutdown
    print("🛑 Platform shutting down")

# Create FastAPI app
app = FastAPI(
    title="Real-time Intelligence Platform",
    description="Multi-domain real-time feature processing and analysis platform",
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

# Include API routers
app.include_router(features_router, prefix="/api", tags=["features"])
app.include_router(replay_router, prefix="/api/replay", tags=["replay"])
app.include_router(backtest_router, prefix="/api/backtest", tags=["backtest"])
app.include_router(rag_router, prefix="/api/rag", tags=["rag"])

@app.get("/")
async def root():
    """Root endpoint with platform information"""
    return {
        "platform": "Real-time Intelligence Platform",
        "version": "1.0.0",
        "mode": PLATFORM_MODE,
        "status": "running",
        "timestamp": int(time.time() * 1000),
        "endpoints": {
            "features": "/api/features/{domain}/{entity}",
            "ingest": "/api/ingest/simple",
            "backtest": "/api/backtest/run", 
            "rag": "/api/rag/query",
            "replay": "/api/replay/sample",
            "health": "/health"
        }
    }

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Proxy /dashboard page (delegates to hkpc_platform implementation if available)."""
    try:
        # Reuse the richer dashboard from packaged module
        from hkpc_platform.api.api_gateway import dashboard as pkg_dashboard  # type: ignore
        return await pkg_dashboard()  # type: ignore
    except Exception:
        # Fallback minimal HTML so user still sees something
        return """
        <html><head><meta charset='utf-8'><title>Dashboard Placeholder</title></head>
        <body style='font-family:Arial;padding:32px;'>
        <h2>Dashboard (Root-Level Entry)</h2>
        <p>检测到你正在运行根目录的 <code>api/api_gateway.py</code>。 推荐改用:</p>
        <pre>uvicorn hkpc_platform.api.api_gateway:app --reload --port 8091</pre>
        <p>那样可以获得完整交互式仪表盘、/metrics 与特征表达式支持。</p>
        <p>当前根版本没有加载内部特征注册表。</p>
        </body></html>
        """

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "platform": "Real-time Intelligence Platform",
        "mode": PLATFORM_MODE,
        "timestamp": int(time.time() * 1000),
        "uptime_ms": int(time.time() * 1000)  # placeholder
    }

@app.get("/info")
async def platform_info():
    """Platform information and capabilities"""
    return {
        "platform": "Real-time Intelligence Platform",
        "description": "Multi-domain real-time intelligence with unified event processing",
        "capabilities": {
            "domains": ["finance", "iot", "robotics", "energy", "security"],
            "features": [
                "Real-time feature computation",
                "Sliding window aggregations", 
                "Anomaly detection",
                "Financial backtesting",
                "Cantonese RAG",
                "Event replay consistency"
            ]
        },
        "architecture": {
            "event_envelope": "Unified event format",
            "feature_registry": "YAML-driven feature definitions",
            "storage": "In-memory + Redis (planned)",
            "streaming": "Kafka (planned)",
            "observability": "Prometheus metrics"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "api.api_gateway:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )