from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import time
import random
from models.backtest.simple_backtest_engine import SimpleBacktestEngine, generate_sample_strategy_signals

router = APIRouter()

class BacktestRequest(BaseModel):
    symbol: str = "BTCUSDT"
    start_date: str = "2024-01-01"
    end_date: str = "2024-01-31" 
    initial_capital: float = 100000.0
    strategy: str = "moving_average_crossover"

class BacktestResponse(BaseModel):
    backtest_id: str
    request: BacktestRequest
    results: Dict[str, Any]
    status: str

@router.post("/backtest/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """Run a financial backtest"""
    try:
        # Generate sample price data (in production would fetch real data)
        price_data = generate_sample_price_data(
            symbol=request.symbol,
            days=30,
            base_price=100.0
        )
        
        # Generate strategy signals
        signals = generate_sample_strategy_signals(price_data)
        
        # Run backtest
        engine = SimpleBacktestEngine(initial_capital=request.initial_capital)
        results = engine.run_backtest(price_data, signals)
        
        backtest_id = f"bt_{request.symbol}_{int(time.time())}"
        
        return BacktestResponse(
            backtest_id=backtest_id,
            request=request,
            results=results,
            status="COMPLETED"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest error: {str(e)}")

@router.get("/backtest/{backtest_id}")
async def get_backtest_results(backtest_id: str):
    """Get backtest results by ID (placeholder - would fetch from storage)"""
    
    # Simulate stored backtest results
    mock_results = {
        "backtest_id": backtest_id,
        "symbol": "BTCUSDT",
        "initial_capital": 100000.0,
        "final_value": 105234.56,
        "total_return": 5.23,
        "total_trades": 12,
        "sharpe_ratio": 1.34,
        "max_drawdown": 8.7,
        "status": "COMPLETED",
        "created_at": int(time.time() * 1000)
    }
    
    return mock_results

@router.get("/backtest/strategies/list")
async def list_available_strategies():
    """List available backtest strategies"""
    
    strategies = [
        {
            "name": "moving_average_crossover",
            "description": "Simple moving average crossover strategy",
            "parameters": ["short_ma_period", "long_ma_period"]
        },
        {
            "name": "mean_reversion",
            "description": "Mean reversion strategy with Bollinger Bands",
            "parameters": ["lookback_period", "std_multiplier"]
        },
        {
            "name": "momentum_trend",
            "description": "Momentum-based trend following",
            "parameters": ["momentum_period", "signal_threshold"]
        }
    ]
    
    return {
        "available_strategies": strategies,
        "total_count": len(strategies)
    }

def generate_sample_price_data(symbol: str, days: int = 30, base_price: float = 100.0) -> List[Dict]:
    """Generate sample price data for backtesting"""
    import math
    
    price_data = []
    current_price = base_price
    
    for day in range(days):
        for hour in range(24):
            # Add some realistic price movement
            change_pct = random.gauss(0, 0.02)  # 2% standard deviation
            current_price *= (1 + change_pct)
            
            # Add some intraday pattern
            intraday_factor = 1 + 0.005 * math.sin(hour * math.pi / 12)
            price_with_intraday = current_price * intraday_factor
            
            timestamp = int(time.time()) + (day * 86400) + (hour * 3600)
            
            price_data.append({
                "timestamp": timestamp,
                "price": round(price_with_intraday, 2),
                "volume": random.randint(1000, 10000)
            })
    
    return price_data