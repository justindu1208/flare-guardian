"""
Wallet State Management Module
Manages portal wallet with cash_balance, btc_holdings, and dynamic total_equity calculation
"""

import asyncio
import random
from datetime import datetime, timezone
from typing import Dict, Any, Literal, Optional, List
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)

TradeAction = Literal["BUY", "SELL", "ESCAPE"]


@dataclass
class WalletState:
    """Portal wallet state with cash and BTC holdings"""
    cash_balance: float = 50000.0  # USDT
    btc_holdings: float = 0.5      # BTC
    last_trade_price: float = 96000.0  # Last known BTC price
    last_trade_time: Optional[datetime] = None
    trade_history: List[Dict[str, Any]] = field(default_factory=list)
    is_escaped: bool = False       # Plasma escape state
    escape_tx_hash: Optional[str] = None
    
    def calculate_total_equity(self, current_btc_price: float) -> float:
        """Calculate total equity: cash + (btc * current_price)"""
        btc_value = self.btc_holdings * current_btc_price
        total = self.cash_balance + btc_value
        return round(total, 2)
    
    def get_portfolio_summary(self, current_btc_price: float) -> Dict[str, Any]:
        """Get complete portfolio summary"""
        total_equity = self.calculate_total_equity(current_btc_price)
        btc_value = self.btc_holdings * current_btc_price
        
        return {
            "cash_balance_usdt": round(self.cash_balance, 2),
            "btc_holdings": round(self.btc_holdings, 6),
            "btc_price_usdt": round(current_btc_price, 2),
            "btc_value_usdt": round(btc_value, 2),
            "total_equity_usdt": total_equity,
            "allocation": {
                "cash_pct": round((self.cash_balance / total_equity) * 100, 1) if total_equity > 0 else 0,
                "btc_pct": round((btc_value / total_equity) * 100, 1) if total_equity > 0 else 0
            },
            "is_escaped": self.is_escaped,
            "last_trade_time": self.last_trade_time.isoformat() if self.last_trade_time else None,
            "trade_count": len(self.trade_history)
        }


class WalletManager:
    """Manages wallet state and trade execution"""
    
    def __init__(self):
        self.state = WalletState()
        self._lock = asyncio.Lock()
        logger.info("[WALLET] Wallet manager initialized with default state")
    
    async def execute_trade(self, action: TradeAction, current_btc_price: float) -> Dict[str, Any]:
        """
        Execute a trade action
        
        BUY: Convert all cash to BTC
        SELL: Convert all BTC to cash
        ESCAPE: Trigger Plasma logic, lock assets
        """
        async with self._lock:
            timestamp = datetime.now(timezone.utc)
            
            if action == "BUY":
                return await self._execute_buy(current_btc_price, timestamp)
            elif action == "SELL":
                return await self._execute_sell(current_btc_price, timestamp)
            elif action == "ESCAPE":
                return await self._execute_escape(current_btc_price, timestamp)
            else:
                raise ValueError(f"Unknown trade action: {action}")
    
    async def _execute_buy(self, price: float, timestamp: datetime) -> Dict[str, Any]:
        """Execute BUY: Convert all cash to BTC"""
        if self.state.cash_balance <= 0:
            return {
                "success": False,
                "action": "BUY",
                "error": "Insufficient cash balance",
                "timestamp": timestamp.isoformat()
            }
        
        # Calculate BTC to buy
        btc_to_buy = self.state.cash_balance / price
        
        # Execute trade
        old_cash = self.state.cash_balance
        _old_btc = self.state.btc_holdings  # noqa: F841
        
        self.state.btc_holdings += btc_to_buy
        self.state.cash_balance = 0.0
        self.state.last_trade_price = price
        self.state.last_trade_time = timestamp
        
        # Record trade
        trade_record = {
            "action": "BUY",
            "timestamp": timestamp.isoformat(),
            "price": price,
            "btc_acquired": round(btc_to_buy, 6),
            "cash_spent": round(old_cash, 2),
            "tx_hash": self._generate_tx_hash()
        }
        self.state.trade_history.append(trade_record)
        
        logger.info(f"[WALLET] BUY executed: {btc_to_buy:.6f} BTC @ ${price:,.2f}")
        
        return {
            "success": True,
            "action": "BUY",
            "timestamp": timestamp.isoformat(),
            "tx_hash": trade_record["tx_hash"],
            "details": {
                "btc_acquired": round(btc_to_buy, 6),
                "cash_spent": round(old_cash, 2),
                "new_btc_holdings": round(self.state.btc_holdings, 6),
                "new_cash_balance": 0.0
            }
        }
    
    async def _execute_sell(self, price: float, timestamp: datetime) -> Dict[str, Any]:
        """Execute SELL: Convert all BTC to cash"""
        if self.state.btc_holdings <= 0:
            return {
                "success": False,
                "action": "SELL",
                "error": "Insufficient BTC holdings",
                "timestamp": timestamp.isoformat()
            }
        
        # Calculate cash from BTC sale
        cash_from_sale = self.state.btc_holdings * price
        
        # Execute trade
        old_btc = self.state.btc_holdings
        _old_cash = self.state.cash_balance  # noqa: F841
        
        self.state.cash_balance += cash_from_sale
        self.state.btc_holdings = 0.0
        self.state.last_trade_price = price
        self.state.last_trade_time = timestamp
        
        # Record trade
        trade_record = {
            "action": "SELL",
            "timestamp": timestamp.isoformat(),
            "price": price,
            "btc_sold": round(old_btc, 6),
            "cash_received": round(cash_from_sale, 2),
            "tx_hash": self._generate_tx_hash()
        }
        self.state.trade_history.append(trade_record)
        
        logger.info(f"[WALLET] SELL executed: {old_btc:.6f} BTC @ ${price:,.2f} = ${cash_from_sale:,.2f}")
        
        return {
            "success": True,
            "action": "SELL",
            "timestamp": timestamp.isoformat(),
            "tx_hash": trade_record["tx_hash"],
            "details": {
                "btc_sold": round(old_btc, 6),
                "cash_received": round(cash_from_sale, 2),
                "new_btc_holdings": 0.0,
                "new_cash_balance": round(self.state.cash_balance, 2)
            }
        }
    
    async def _execute_escape(self, price: float, timestamp: datetime) -> Dict[str, Any]:
        """Execute ESCAPE: Trigger Plasma logic, lock assets to cold wallet simulation"""
        # Generate escape transaction hash
        escape_hash = self._generate_tx_hash()
        
        # Calculate current values
        btc_value = self.state.btc_holdings * price
        
        self.state.is_escaped = True
        self.state.escape_tx_hash = escape_hash
        self.state.last_trade_time = timestamp
        
        # Record escape
        trade_record = {
            "action": "ESCAPE",
            "timestamp": timestamp.isoformat(),
            "btc_price": price,
            "btc_holdings": round(self.state.btc_holdings, 6),
            "cash_balance": round(self.state.cash_balance, 2),
            "total_value_secured": round(self.state.cash_balance + btc_value, 2),
            "escape_tx_hash": escape_hash
        }
        self.state.trade_history.append(trade_record)
        
        logger.info(f"[WALLET] ESCAPE triggered! Assets locked. TX: {escape_hash[:20]}...")
        
        return {
            "success": True,
            "action": "ESCAPE",
            "timestamp": timestamp.isoformat(),
            "escape_tx_hash": escape_hash,
            "details": {
                "btc_secured": round(self.state.btc_holdings, 6),
                "cash_secured": round(self.state.cash_balance, 2),
                "total_value_usdt": round(self.state.cash_balance + btc_value, 2),
                "status": "ASSETS_LOCKED_TO_COLD_WALLET"
            }
        }
    
    def _generate_tx_hash(self) -> str:
        """Generate a realistic-looking transaction hash"""
        hex_chars = "0123456789abcdef"
        return "0x" + "".join(random.choice(hex_chars) for _ in range(64))
    
    def get_state(self, current_btc_price: float) -> Dict[str, Any]:
        """Get current wallet state"""
        return self.state.get_portfolio_summary(current_btc_price)
    
    def reset(self):
        """Reset wallet to initial state (for testing)"""
        self.state = WalletState()
        logger.info("[WALLET] Wallet state reset to default")


# Global wallet manager instance
wallet_manager = WalletManager()
