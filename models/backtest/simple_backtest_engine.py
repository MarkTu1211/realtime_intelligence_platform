import pandas as pd
import numpy as np
import time
from typing import Dict, List, Any, Optional

class SimpleBacktestEngine:
    """
    Extremely simplified placeholder:
    - Takes historical price data
    - Runs a basic strategy (buy/sell signals)
    - Calculates PnL and basic metrics
    """
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.transaction_cost = 0.001  # 0.1% per trade
    
    def run_backtest(self, price_data: List[Dict], strategy_signals: List[int]) -> Dict[str, Any]:
        """
        Run backtest on price data with strategy signals
        
        Args:
            price_data: List of {"timestamp": ts, "price": float}
            strategy_signals: List of signals (1=buy, -1=sell, 0=hold)
        
        Returns:
            Backtest results dictionary
        """
        if len(price_data) != len(strategy_signals):
            raise ValueError("Price data and signals must have same length")
        
        portfolio_value = [self.initial_capital]
        cash = self.initial_capital
        position = 0.0  # number of shares held
        trades = []
        
        for i, (data_point, signal) in enumerate(zip(price_data, strategy_signals)):
            price = data_point["price"]
            timestamp = data_point.get("timestamp", i)
            
            # Execute trades based on signal
            if signal == 1 and cash > 0:  # Buy signal
                shares_to_buy = cash / (price * (1 + self.transaction_cost))
                transaction_cost = cash * self.transaction_cost
                cash -= (shares_to_buy * price + transaction_cost)
                position += shares_to_buy
                
                trades.append({
                    "timestamp": timestamp,
                    "action": "BUY",
                    "shares": shares_to_buy,
                    "price": price,
                    "cost": transaction_cost
                })
                
            elif signal == -1 and position > 0:  # Sell signal
                proceeds = position * price
                transaction_cost = proceeds * self.transaction_cost
                cash += (proceeds - transaction_cost)
                
                trades.append({
                    "timestamp": timestamp,
                    "action": "SELL",
                    "shares": position,
                    "price": price,
                    "cost": transaction_cost
                })
                
                position = 0.0
            
            # Calculate current portfolio value
            current_value = cash + (position * price)
            portfolio_value.append(current_value)
        
        # Calculate metrics
        final_value = portfolio_value[-1]
        total_return = (final_value - self.initial_capital) / self.initial_capital
        
        # Simple Sharpe ratio approximation (assuming daily data)
        returns = np.diff(portfolio_value) / portfolio_value[:-1]
        sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) > 0 else 0
        
        max_value = max(portfolio_value)
        current_drawdown = (max_value - final_value) / max_value
        
        results = {
            "initial_capital": self.initial_capital,
            "final_value": round(final_value, 2),
            "total_return": round(total_return * 100, 2),  # percentage
            "total_trades": len(trades),
            "sharpe_ratio": round(sharpe_ratio, 3),
            "max_drawdown": round(current_drawdown * 100, 2),
            "portfolio_timeline": portfolio_value[:10],  # first 10 points for preview
            "trades": trades[:5],  # first 5 trades for preview
            "backtest_duration_ms": time.time() * 1000  # placeholder
        }
        
        return results

def generate_sample_strategy_signals(price_data: List[Dict]) -> List[int]:
    """
    Generate simple moving average crossover signals
    Returns: List of signals (1=buy, -1=sell, 0=hold)
    """
    if len(price_data) < 10:
        return [0] * len(price_data)
    
    prices = [d["price"] for d in price_data]
    signals = [0] * len(prices)
    
    # Simple MA crossover
    short_ma = 5
    long_ma = 10
    
    for i in range(long_ma, len(prices)):
        short_avg = np.mean(prices[i-short_ma:i])
        long_avg = np.mean(prices[i-long_ma:i])
        prev_short = np.mean(prices[i-short_ma-1:i-1])
        prev_long = np.mean(prices[i-long_ma-1:i-1])
        
        # Golden cross (short MA crosses above long MA) - Buy signal
        if short_avg > long_avg and prev_short <= prev_long:
            signals[i] = 1
        # Death cross (short MA crosses below long MA) - Sell signal
        elif short_avg < long_avg and prev_short >= prev_long:
            signals[i] = -1
    
    return signals