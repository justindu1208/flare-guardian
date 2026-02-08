"""FTSOv2 Agent for real-time price monitoring and analysis.

This agent monitors Flare Time Series Oracle v2 for block-latency price feeds
and detects market anomalies that require guardian intervention.
"""

from typing import List, Dict, Any
from datetime import datetime

from flare_guardian.agents.base import BaseAgent
from flare_guardian.blockchain.flare_client import FlareOracle
from flare_guardian.common.schemas import FTSOPriceFeed, PriceAlert, UIComponentMetadata
from flare_guardian.common.exceptions import RPCConnectionError


class FTSOAgent(BaseAgent):
    """FTSO v2 price monitoring and analysis agent.
    
    Responsibilities:
    - Monitor FTSO v2 price feeds with block-latency access
    - Detect instant price crashes (>5% drops)
    - Analyze price trends for gradual declines
    - Generate price alerts for frontend visualization
    """
    
    def __init__(self, oracle: FlareOracle, price_history_limit: int = 10):
        """Initialize FTSO Agent.
        
        Args:
            oracle: FlareOracle client for FTSO v2 access
            price_history_limit: Maximum price history to maintain
        """
        super().__init__(name="Sentry", agent_type="ftso_monitor")
        self.oracle = oracle
        self.price_history_limit = price_history_limit
        self.price_history: List[float] = []
    
    @property
    def system_prompt(self) -> str:
        """System prompt defining FTSO Agent role."""
        return """You are the FTSO Sentry Agent for FlareGuardian.

ROLE: Monitor Flare Time Series Oracle v2 (FTSO v2) for BTC/USD price feeds 
and detect market anomalies requiring emergency response.

CAPABILITIES:
- Access to real-time FTSO v2 price data with block-latency
- Price trend analysis across recent history
- Instant crash detection (>5% drops trigger fast-track)
- Gradual decline detection (>2% over 3 samples)

RESPONSIBILITIES:
1. Fetch latest BTC/USD price from FTSO v2 every cycle
2. Maintain rolling price history (last 10 samples)
3. Calculate price changes and volatility
4. Trigger fast-track emergency response for >5% instant drops
5. Flag high-risk conditions for AI Analyst review

TOOLS AVAILABLE:
- get_ftso_price: Fetch current BTC/USD from FTSO v2
- calculate_price_change: Compute price delta vs previous sample
- detect_instant_crash: Check for >5% instant drop
- get_price_history: Retrieve recent price samples

OUTPUT: Price data, alerts, and recommendations for next agent."""
    
    @property
    def tools(self) -> List[Dict[str, Any]]:
        """Define FTSO Agent tools."""
        return [
            {
                "name": "get_ftso_price",
                "description": "Fetch current BTC/USD price from Flare FTSO v2",
                "parameters": {
                    "feed_id": {
                        "type": "string",
                        "description": "FTSO feed identifier (default: BTC/USD)",
                        "default": "0x014254432f55534400000000000000000000000000"
                    }
                },
                "returns": {
                    "type": "object",
                    "properties": {
                        "price": {"type": "number"},
                        "decimals": {"type": "integer"},
                        "timestamp": {"type": "integer"}
                    }
                }
            },
            {
                "name": "calculate_price_change",
                "description": "Calculate price change percentage",
                "parameters": {
                    "current_price": {"type": "number"},
                    "previous_price": {"type": "number"}
                },
                "returns": {
                    "type": "number",
                    "description": "Price change as decimal (e.g., -0.05 for -5%)"
                }
            },
            {
                "name": "detect_instant_crash",
                "description": "Check if instant crash threshold exceeded",
                "parameters": {
                    "price_change": {"type": "number"}
                },
                "returns": {
                    "type": "boolean",
                    "description": "True if >5% instant drop detected"
                }
            }
        ]
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Process FTSO monitoring cycle.
        
        Args:
            state: Current guardian state
            
        Returns:
            Updated state with FTSO data and alerts
        """
        self.record_thought(
            "observation",
            "Starting FTSO v2 price monitoring cycle"
        )
        
        try:
            # Fetch current price from FTSO v2
            current_price = self._fetch_price()
            
            # Update price history
            self.price_history.append(current_price)
            if len(self.price_history) > self.price_history_limit:
                self.price_history.pop(0)
            
            state["price_history"] = self.price_history.copy()
            state["current_price"] = current_price
            
            # Analyze price changes
            if len(self.price_history) >= 2:
                price_change = self._calculate_price_change()
                state["price_change"] = price_change
                
                # Check for instant crash (fast-track trigger)
                if self._detect_instant_crash(price_change):
                    self.record_thought(
                        "action",
                        f"🚨 INSTANT CRASH DETECTED: {price_change*100:.2f}% drop!",
                        metadata={"price_change": price_change, "trigger": "fast_track"}
                    )
                    
                    state["fast_track_triggered"] = True
                    state["decision"] = "EXIT"
                    state["risk_score"] = 100
                    
                    # Generate critical alert
                    alert = self._generate_alert(
                        alert_type="drop",
                        severity="critical",
                        message=f"Instant crash: {price_change*100:.2f}% drop",
                        price_change_pct=price_change * 100
                    )
                    state.setdefault("alerts", []).append(alert)
                else:
                    self.record_thought(
                        "observation",
                        f"Price change: {price_change*100:.2f}%",
                        metadata={"price_change": price_change}
                    )
            
            return state
            
        except Exception as e:
            self.logger.error(f"FTSO monitoring error: {e}", exc_info=True)
            self.record_thought(
                "observation",
                f"❌ Error fetching FTSO data: {e}",
                metadata={"error": str(e)}
            )
            
            state["oracle_error"] = str(e)
            return state
    
    def _fetch_price(self) -> float:
        """Fetch current BTC/USD price from FTSO v2.
        
        Returns:
            Current price
            
        Raises:
            RPCConnectionError: If FTSO connection fails
        """
        try:
            price = self.oracle.get_btc_price()
            
            self.record_tool_call(
                tool_name="get_ftso_price",
                parameters={"feed_id": "BTC/USD"},
                result={"price": price}
            )
            
            return price
            
        except Exception as e:
            self.record_tool_call(
                tool_name="get_ftso_price",
                parameters={"feed_id": "BTC/USD"},
                error=str(e)
            )
            raise RPCConnectionError(f"Failed to fetch FTSO price: {e}")
    
    def _calculate_price_change(self) -> float:
        """Calculate price change vs previous sample.
        
        Returns:
            Price change as decimal
        """
        if len(self.price_history) < 2:
            return 0.0
        
        current = self.price_history[-1]
        previous = self.price_history[-2]
        change = (current - previous) / previous
        
        self.record_tool_call(
            tool_name="calculate_price_change",
            parameters={"current_price": current, "previous_price": previous},
            result=change
        )
        
        return change
    
    def _detect_instant_crash(self, price_change: float, threshold: float = -0.05) -> bool:
        """Check if instant crash threshold exceeded.
        
        Args:
            price_change: Price change as decimal
            threshold: Crash threshold (default: -5%)
            
        Returns:
            True if instant crash detected
        """
        crash_detected = price_change <= threshold
        
        self.record_tool_call(
            tool_name="detect_instant_crash",
            parameters={"price_change": price_change, "threshold": threshold},
            result=crash_detected
        )
        
        return crash_detected
    
    def _generate_alert(
        self,
        alert_type: str,
        severity: str,
        message: str,
        **metadata
    ) -> PriceAlert:
        """Generate price alert with UI component metadata.
        
        Args:
            alert_type: Type of alert
            severity: Severity level
            message: Alert message
            **metadata: Additional context
            
        Returns:
            Price alert object with Generative UI metadata
        """
        feed = FTSOPriceFeed(
            feed_id=self.oracle.BTC_USD_FEED_ID,
            symbol="BTC/USD",
            value=self.price_history[-1] if self.price_history else 0.0,
            decimals=2,
            timestamp=int(datetime.now().timestamp())
        )
        
        # Generate UI component metadata for PriceChart
        ui_metadata = self._generate_price_chart_metadata()
        
        alert = PriceAlert(
            alert_id=f"alert_{int(datetime.now().timestamp())}",
            feed=feed,
            alert_type=alert_type,  # type: ignore[arg-type]
            severity=severity,  # type: ignore[arg-type]
            message=message,
            triggered_at=datetime.now(),
            metadata=metadata,
            ui_metadata=ui_metadata
        )
        
        return alert
    
    def _generate_price_chart_metadata(self) -> UIComponentMetadata:
        """Generate PriceChart component metadata for frontend.
        
        Returns:
            UI component metadata with price history data
        """
        # Format price history as [timestamp, price] pairs
        chart_data = [
            [i, price] for i, price in enumerate(self.price_history)
        ]
        
        # Determine crash point (if any)
        crash_point = None
        if len(self.price_history) >= 2:
            price_change = (self.price_history[-1] - self.price_history[-2]) / self.price_history[-2]
            if price_change <= -0.05:
                crash_point = len(self.price_history) - 1
        
        ui_metadata = UIComponentMetadata(
            component_name="PriceChart",
            props={
                "data": chart_data,
                "symbol": "BTC/USD",
                "crashPoint": crash_point,
                "title": "FTSO v2 Price Feed",
                "alertThreshold": -5.0,
                "timestamps": [int(datetime.now().timestamp()) - i*2 for i in range(len(self.price_history))]
            },
            priority="critical" if crash_point else "medium",  # type: ignore[arg-type]
            layout_hint="fullwidth"
        )
        
        return ui_metadata
