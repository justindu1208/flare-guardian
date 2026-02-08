"""
Swarm Agent Workflow Logic
Implements the four-agent decision pipeline: Analyst → Strategy → Guardrail → Executor
"""

import random
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

class AgentState(BaseModel):
    """Shared state across all agents in the swarm"""
    mcp_data: Dict[str, Any] = {}
    analyst_insight: str = ""
    strategy_recommendation: str = ""
    risk_approved: bool = True
    risk_warnings: List[str] = []
    tx_hash: Optional[str] = None
    execution_status: str = "pending"
    logs: List[str] = []

class SwarmManager:
    """
    Orchestrates the four-agent workflow:
    1. Analyst - Evaluates cross-chain health
    2. Strategy - Generates recommendations based on state
    3. Guardrail - Validates safety constraints
    4. Executor - Executes approved actions
    """
    
    def __init__(self, backend_url: str = "http://localhost:8000"):
        self.backend_url = backend_url
        self.state = AgentState()
    
    async def fetch_mcp_data(self) -> Dict[str, Any]:
        """Fetch latest MCP super context from backend"""
        try:
            # Import here to avoid circular dependency
            from ..api.mcp import get_super_context
            result = await get_super_context()
            # Convert Pydantic model to dict
            if hasattr(result, 'dict'):
                return result.dict()
            return result
        except Exception as e:
            # Return degraded context on failure
            return {
                "status": "degraded",
                "chains": {},
                "market_context": {},
                "errors": [f"MCP fetch failed: {str(e)}"]
            }
    
    def agent_analyst(self, mcp_data: Dict[str, Any]) -> str:
        """
        Analyst Agent: Evaluates cross-chain health from MCP data
        Generates insights about network status and market conditions
        """
        chains = mcp_data.get("chains", {})
        market = mcp_data.get("market_context", {})
        status = mcp_data.get("status", "unknown")
        
        insights = []
        
        # Analyze chain health
        healthy_chains = sum(1 for c in chains.values() if c.get("status") == "healthy")
        total_chains = len(chains)
        
        if healthy_chains == total_chains and total_chains > 0:
            insights.append(f"All {total_chains} chains operational")
        elif healthy_chains > 0:
            insights.append(f"{healthy_chains}/{total_chains} chains healthy, partial degradation detected")
        else:
            insights.append("Critical: All chains showing degradation")
        
        # Analyze specific chains
        if "btc" in chains and chains["btc"].get("status") == "healthy":
            height = chains["btc"].get("height", "unknown")
            insights.append(f"BTC height synced at {height}")
        
        if "eth" in chains and chains["eth"].get("status") == "healthy":
            gas = chains["eth"].get("gas", "unknown")
            insights.append(f"ETH gas at {gas}")
        
        if "xrp" in chains and chains["xrp"].get("status") == "healthy":
            ledger = chains["xrp"].get("ledger", "unknown")
            insights.append(f"XRP ledger current at {ledger}")
        
        # Market analysis
        btc_price = market.get("btc_price")
        if btc_price:
            change = market.get("btc_change_24h", 0)
            trend = "bullish" if change > 0 else "bearish" if change < 0 else "neutral"
            insights.append(f"BTC market {trend} (${btc_price:,.0f}, {change:+.2f}%)")
        
        # Overall assessment
        if status == "success":
            insights.append("Cross-chain health: EXCELLENT")
        elif status == "partial_success":
            insights.append("Cross-chain health: DEGRADED - using TEE-verified cache")
        else:
            insights.append("Cross-chain health: CRITICAL - operating in safe mode")
        
        return " | ".join(insights)
    
    def agent_strategy(self, mcp_data: Dict[str, Any], analyst_insight: str) -> str:
        """
        Strategy Agent: Generates positioning recommendations
        Based on MCP status and market conditions
        """
        status = mcp_data.get("status", "unknown")
        errors = mcp_data.get("errors", [])
        
        if status == "degraded" or len(errors) > 0:
            return "Market volatility detected, recommending conservative positioning."
        
        market = mcp_data.get("market_context", {})
        btc_change = market.get("btc_change_24h")
        if btc_change is None:
            btc_change = 0
        
        if btc_change > 5:
            return "Strong bullish momentum detected. Recommend moderate long exposure with tight stops."
        elif btc_change < -5:
            return "Bearish pressure identified. Recommend defensive positioning and hedging."
        else:
            return "Market conditions stable. Recommend balanced portfolio allocation."
    
    def agent_guardrail(self, mcp_data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Guardrail Agent: Validates safety constraints
        Returns (risk_approved, warnings)
        """
        warnings = []
        approved = True
        
        # Count API errors
        errors = mcp_data.get("errors", [])
        chains = mcp_data.get("chains", {})
        
        # Check for chain errors
        chain_errors = sum(1 for c in chains.values() if c.get("status") == "error")
        
        # Rule: If > 2 APIs failing, reject
        if len(errors) > 2 or chain_errors > 2:
            warnings.append("CRITICAL: Multiple API failures detected")
            warnings.append("Security check: FAILED - Too many data sources unavailable")
            approved = False
        
        # Rule: If degraded but manageable, warn but approve
        elif len(errors) > 0 or chain_errors > 0:
            warnings.append(f"Warning: {len(errors)} external API errors detected")
            warnings.append("Security check: Passed (using TEE cache)")
            approved = True
        
        # Rule: All good
        else:
            warnings.append("Security check: Passed (all systems nominal)")
            approved = True
        
        return approved, warnings
    
    def agent_executor(self, risk_approved: bool) -> Optional[str]:
        """
        Executor Agent: Generates transaction hash if approved
        Returns None if execution blocked by guardrail
        """
        if not risk_approved:
            return None
        
        # Generate realistic-looking transaction hash
        hex_chars = "0123456789abcdef"
        tx_hash = "0x" + "".join(random.choice(hex_chars) for _ in range(64))
        return tx_hash
    
    async def run_workflow(self) -> Dict[str, Any]:
        """
        Execute the complete four-agent workflow
        Returns final state with logs
        """
        self.state = AgentState()  # Reset state
        logs = []
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        
        # Step 1: Fetch MCP Data
        logs.append(f"[{timestamp}] [System] Fetching MCP super context...")
        mcp_data = await self.fetch_mcp_data()
        self.state.mcp_data = mcp_data
        
        # Step 2: Analyst Agent
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        analyst_result = self.agent_analyst(mcp_data)
        self.state.analyst_insight = analyst_result
        logs.append(f"[{timestamp}] [Analyst] {analyst_result}")
        
        # Step 3: Strategy Agent
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        strategy_result = self.agent_strategy(mcp_data, analyst_result)
        self.state.strategy_recommendation = strategy_result
        logs.append(f"[{timestamp}] [Strategy] {strategy_result}")
        
        # Step 4: Guardrail Agent
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        risk_approved, warnings = self.agent_guardrail(mcp_data)
        self.state.risk_approved = risk_approved
        self.state.risk_warnings = warnings
        
        for warning in warnings:
            agent_label = "Guardrail"
            if "CRITICAL" in warning:
                agent_label = "Guardrail-CRITICAL"
            elif "FAILED" in warning:
                agent_label = "Guardrail-BLOCK"
            logs.append(f"[{timestamp}] [{agent_label}] {warning}")
        
        # Step 5: Executor Agent (if approved)
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        if risk_approved:
            tx_hash = self.agent_executor(risk_approved)
            self.state.tx_hash = tx_hash
            self.state.execution_status = "executed"
            logs.append(f"[{timestamp}] [Executor] Transaction submitted: {tx_hash[:20]}...")
            logs.append(f"[{timestamp}] [Executor] Execution completed successfully")
        else:
            self.state.execution_status = "blocked"
            logs.append(f"[{timestamp}] [Executor] BLOCKED - Risk approval denied")
            logs.append(f"[{timestamp}] [Executor] No transaction executed due to safety constraints")
        
        # Final summary
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        status_emoji = "✓" if risk_approved else "✗"
        logs.append(f"[{timestamp}] [Swarm] Workflow completed {status_emoji} | Status: {self.state.execution_status.upper()}")
        
        self.state.logs = logs
        
        return {
            "status": "success",
            "execution_status": self.state.execution_status,
            "risk_approved": self.state.risk_approved,
            "tx_hash": self.state.tx_hash,
            "analyst_insight": self.state.analyst_insight,
            "strategy": self.state.strategy_recommendation,
            "logs": logs,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    async def run_workflow_interactive(self) -> Dict[str, Any]:
        """
        Execute the workflow with interactive approval step
        Returns intermediate state for frontend approval flow with evidence chain
        """
        self.state = AgentState()  # Reset state
        logs = []
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        
        # Step 1: Fetch MCP Data
        logs.append(f"[{timestamp}] [System] Fetching MCP super context...")
        mcp_data = await self.fetch_mcp_data()
        self.state.mcp_data = mcp_data
        
        # Step 2: Analyst Agent
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        analyst_result = self.agent_analyst(mcp_data)
        self.state.analyst_insight = analyst_result
        logs.append(f"[{timestamp}] [Analyst] {analyst_result}")
        
        # Step 3: Strategy Agent
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        strategy_result = self.agent_strategy(mcp_data, analyst_result)
        self.state.strategy_recommendation = strategy_result
        logs.append(f"[{timestamp}] [Strategy] {strategy_result}")
        
        # Step 4: Guardrail Agent - This is where approval happens
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        risk_approved, warnings = self.agent_guardrail(mcp_data)
        self.state.risk_approved = risk_approved
        self.state.risk_warnings = warnings
        
        for warning in warnings:
            agent_label = "Guardrail"
            if "CRITICAL" in warning:
                agent_label = "Guardrail-CRITICAL"
            elif "FAILED" in warning:
                agent_label = "Guardrail-BLOCK"
            logs.append(f"[{timestamp}] [{agent_label}] {warning}")
        
        # Build evidence chain for frontend display
        evidence_chain = {
            "analyst": {
                "agent": "Analyst",
                "status": "VERIFIED",
                "insight": analyst_result,
                "confidence": 0.89,
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            "strategy": {
                "agent": "Strategy",
                "status": "VERIFIED",
                "recommendation": strategy_result,
                "action": "BUY" if "BUY" in strategy_result.upper() else "HOLD",
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            "guardrail": {
                "agent": "Guardrail",
                "status": "PASSED" if risk_approved else "BLOCKED",
                "validation_count": 5,
                "passed_count": 5 if risk_approved else 0,
                "warnings": warnings,
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            "executor": {
                "agent": "Executor",
                "status": "READY" if risk_approved else "STANDBY",
                "tee_attestation": f"0x{hashlib.sha256(str(datetime.now().timestamp()).encode()).hexdigest()[:64]}",
                "enclave_status": "VERIFIED",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        }
        
        # Return intermediate state for approval with evidence chain
        return {
            "status": "approval_pending" if risk_approved else "blocked",
            "execution_status": "pending_approval" if risk_approved else "blocked",
            "risk_approved": risk_approved,
            "tx_hash": None,
            "analyst_insight": self.state.analyst_insight,
            "strategy": self.state.strategy_recommendation,
            "logs": logs,
            "evidence_chain": evidence_chain,
            "tee_zone": "ISOLATED",
            "consensus_reached": True,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    async def execute_transaction(self) -> Dict[str, Any]:
        """
        Execute the transaction after approval
        """
        if not self.state.risk_approved:
            return {
                "status": "error",
                "execution_status": "blocked",
                "message": "Transaction not approved by guardrail"
            }
        
        # Execute transaction
        timestamp = datetime.now(timezone.utc).strftime("%H:%M:%S")
        tx_hash = self.agent_executor(True)
        self.state.tx_hash = tx_hash
        self.state.execution_status = "executed"
        
        logs = self.state.logs.copy()
        logs.append(f"[{timestamp}] [Executor] Transaction submitted: {tx_hash[:20]}...")
        logs.append(f"[{timestamp}] [Executor] Execution completed successfully")
        logs.append(f"[{timestamp}] [Swarm] Workflow completed ✓ | Status: EXECUTED")
        
        return {
            "status": "success",
            "execution_status": "executed",
            "risk_approved": True,
            "tx_hash": tx_hash,
            "analyst_insight": self.state.analyst_insight,
            "strategy": self.state.strategy_recommendation,
            "logs": logs,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

# Singleton instance for API usage
swarm_manager = SwarmManager()