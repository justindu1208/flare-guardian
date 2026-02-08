"""Sentry Agent for FlareGuardian.

Monitors FTSO price feeds and detects instant crashes.
"""

from typing import Dict, Any, List
import logging
from datetime import datetime
from flare_guardian.agents.base import BaseAgent
from flare_guardian.blockchain.flare_client import FlareOracle


logger = logging.getLogger(__name__)


class SentryAgent(BaseAgent):
    """Sentry agent: Monitors FTSO price feed and detects instant crashes."""
    
    def __init__(self):
        super().__init__(name="SENTRY", agent_type="monitoring")
        self.oracle = FlareOracle()
    
    @property
    def system_prompt(self) -> str:
        return """You are the SENTRY agent for FlareGuardian. Your role is to continuously monitor the FTSO price feeds and detect sudden market crashes or anomalies."""
    
    @property
    def tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "get_ftso_price",
                "description": "Get current price from FTSO oracle",
                "parameters": {
                    "feed_id": {"type": "string", "description": "FTSO feed identifier"}
                },
                "returns": {"type": "number", "description": "Current price value"}
            }
        ]
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Monitor FTSO price feed and detect crashes."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            # Fetch current BTC price from Flare FTSO v2
            current_price = self.oracle.get_btc_price()
            
            # Update price history (keep last N prices)
            if 'price_history' not in state:
                state['price_history'] = []
            state['price_history'].append(current_price)
            if len(state['price_history']) > 10:  # Keep last 10 prices
                state['price_history'].pop(0)
            
            log_msg = f"[{timestamp}] SENTRY: BTC/USD = ${current_price:,.2f}"
            if 'logs' not in state:
                state['logs'] = []
            state['logs'].append(log_msg)
            logger.info(log_msg)
            
            # Store current price in state
            state['current_price'] = current_price
            
            # Check for fast-track crash trigger
            if len(state['price_history']) >= 2:
                previous_price = state['price_history'][-2]
                price_change = (current_price - previous_price) / previous_price
                
                if price_change <= -0.05:  # 5% drop triggers fast-track
                    state['fast_track_triggered'] = True
                    state['decision'] = "EXIT"
                    state['risk_score'] = 100
                    
                    alert_msg = (
                        f"[{timestamp}] 🚨 FAST-TRACK TRIGGERED! "
                        f"Instant drop: {price_change*100:.2f}% "
                        f"(${previous_price:,.2f} → ${current_price:,.2f})"
                    )
                    state['logs'].append(alert_msg)
                    logger.critical(alert_msg)
                    
                    self.record_thought(
                        "action",
                        f"🚨 Fast-track triggered! Price dropped {price_change*100:.2f}%",
                        metadata={"price_change": price_change}
                    )
            
            self.record_thought(
                "observation",
                f"Monitoring BTC/USD: ${current_price:,.2f}",
                metadata={"price": current_price}
            )
            
            return state
            
        except Exception as e:
            error_msg = f"[{timestamp}] SENTRY ERROR: {e}"
            if 'logs' not in state:
                state['logs'] = []
            state['logs'].append(error_msg)
            logger.error(error_msg, exc_info=True)
            
            self.record_thought(
                "error",
                f"Sentry monitoring error: {str(e)}",
                metadata={"error": str(e)}
            )
            
            return state