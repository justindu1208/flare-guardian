"""FlareGuardian Swarm - LangGraph-based Multi-Agent Emergency Response System.

This module implements the "Brain" of FlareGuardian using LangGraph orchestration
with Gemini AI for intelligent market analysis and emergency decision-making.
"""

import logging
from typing import List, Literal, Optional, TypedDict, Annotated
from datetime import datetime
import json
import os

from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END
import google.generativeai as genai  # Google AI SDK

from flare_guardian.blockchain.flare_client import FlareOracle
from flare_guardian.blockchain.plasma_client import PlasmaExecutor
from flare_guardian.security.guardrails import ExecutionGuardrail
from flare_guardian.security.attestation import get_system_attestation

logger = logging.getLogger(__name__)


# ============================================================================
# STATE DEFINITION
# ============================================================================

class GuardianState(BaseModel):
    """State tracking for FlareGuardian multi-agent swarm."""
    
    price_history: List[float] = Field(
        default_factory=list,
        description="Last 10 FTSO BTC/USD prices"
    )
    
    current_risk_score: int = Field(
        default=0,
        ge=0,
        le=100,
        description="Risk assessment score (0-100)"
    )
    
    decision: Literal["HOLD", "MONITOR", "EXIT"] = Field(
        default="HOLD",
        description="Current guardian decision"
    )
    
    logs: List[str] = Field(
        default_factory=list,
        description="AI reasoning and action logs"
    )
    
    fast_track_triggered: bool = Field(
        default=False,
        description="Whether fast-track bypass was triggered"
    )
    
    emergency_transfer_tx: Optional[str] = Field(
        default=None,
        description="Transaction hash of emergency transfer"
    )
    
    class Config:
        arbitrary_types_allowed = True


# ============================================================================
# CONFIGURATION
# ============================================================================

class GuardianConfig(BaseModel):
    """Configuration for FlareGuardian swarm."""
    
    max_price_history: int = Field(default=10, description="Max price history to track")
    fast_track_threshold: float = Field(default=0.05, description="5% instant drop triggers fast-track")
    gradual_risk_threshold: float = Field(default=0.02, description="2% drop over 3 samples flags risk")
    min_exit_value_usd: float = Field(default=10.0, description="Minimum value for exit action")
    emergency_recipient: str = Field(default="0x0000000000000000000000000000000000000000")
    emergency_amount_xpl: float = Field(default=0.01, description="Amount to transfer in emergency")
    gemini_model: str = Field(default="gemini-2.0-flash-exp", description="Gemini model for analysis")
    gemini_api_key: Optional[str] = Field(default=None, description="Gemini API key")
    safe_wallet_list: List[str] = Field(
        default=[
            "0xSafeVault1234567890abcdef",
            "0xRecoveryWallet0987654321fedcba",
            "0xEmergencyFund1357924680acegik"
        ],
        description="List of approved safe wallet addresses"
    )


# ============================================================================
# NODE: SENTRY (FTSO Price Monitoring)
# ============================================================================

def sentry_node(state: GuardianState, oracle: FlareOracle, config: GuardianConfig) -> GuardianState:
    """Sentry node: Monitors FTSO price feed and detects instant crashes with trend analysis.
    
    This is the "Eyes" of FlareGuardian - constantly watching the blockchain.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        # Fetch current BTC price from Flare FTSO v2
        current_price = oracle.get_btc_price()
        
        # Update price history (keep last N prices)
        state.price_history.append(current_price)
        if len(state.price_history) > config.max_price_history:
            state.price_history.pop(0)
        
        # Determine trend
        trend = "stable"
        if len(state.price_history) >= 2:
            price_change = (current_price - state.price_history[-2]) / state.price_history[-2]
            trend = "up" if price_change > 0.01 else "down" if price_change < -0.01 else "stable"
        
        log_msg = f"[{timestamp}] SENTRY: BTC/USD = ${current_price:,.2f} (Trend: {trend})"
        state.logs.append(log_msg)
        logger.info(log_msg)
        
        # FAST-TRACK DETECTION: Check for instant crash
        if len(state.price_history) >= 2:
            previous_price = state.price_history[-2]
            price_change = (current_price - previous_price) / previous_price
            
            if price_change <= -config.fast_track_threshold:
                # CRITICAL: Instant crash detected!
                state.fast_track_triggered = True
                state.decision = "EXIT"
                state.current_risk_score = 100
                
                alert_msg = (
                    f"[{timestamp}] 🚨 FAST-TRACK TRIGGERED! "
                    f"Instant drop: {price_change*100:.2f}% "
                    f"(${previous_price:,.2f} → ${current_price:,.2f})"
                )
                state.logs.append(alert_msg)
                logger.critical(alert_msg)
        
        # Store trend for downstream agents
        setattr(state, 'price_trend', trend)
        setattr(state, 'current_price', current_price)
        
        return state
        
    except Exception as e:
        error_msg = f"[{timestamp}] SENTRY ERROR: {e}"
        state.logs.append(error_msg)
        logger.error(error_msg, exc_info=True)
        return state


# ============================================================================
# NODE: ANALYST (Gemini-Powered Risk Analysis)
# ============================================================================

def analyst_node(state: GuardianState, config: GuardianConfig) -> GuardianState:
    """Analyst node: Uses Gemini AI to analyze price trends and assess risk with FDC integration.
    
    This is the "Brain" of FlareGuardian - making intelligent decisions.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Skip if fast-track already triggered
    if state.fast_track_triggered:
        state.logs.append(f"[{timestamp}] ANALYST: Skipped (fast-track active)")
        return state
    
    try:
        # Need at least 3 prices for trend analysis
        if len(state.price_history) < 3:
            state.logs.append(f"[{timestamp}] ANALYST: Insufficient data for analysis")
            return state
        
        # Calculate recent price change and trend
        recent_prices = state.price_history[-3:]
        first_price = recent_prices[0]
        last_price = recent_prices[-1]
        price_change = (last_price - first_price) / first_price
        trend = getattr(state, 'price_trend', 'stable')
        
        # Simulate FDC cross-chain fact (in production, would come from FDC agent)
        fdc_fact = {
            "chain": "Bitcoin",
            "event": "whale_movement",
            "amount": 1250.5,
            "direction": "outflow",
            "verified": True
        }
        
        # Build AI analysis prompt
        prompt = f"""You are a financial risk analyst for FlareGuardian, an AI-powered emergency response system.

CURRENT DATA:
- BTC/USD Price: ${last_price:,.2f} (Trend: {trend})
- Price Change: {price_change*100:.2f}% over 3 samples
- Cross-Chain Event: {fdc_fact['amount']} BTC {fdc_fact['direction']} on {fdc_fact['chain']}

TASK: Analyze combined FTSO + FDC data and provide:
1. Risk Score (0-100): Overall threat level
2. Decision: HOLD, MONITOR, or EXIT
3. Reasoning: Detailed explanation (minimum 50 characters)
4. Confidence: 0-100% certainty

SECURITY CONTEXT:
- This decision will pass through Guardrail validation
- Executor requires TEE attestation verification
- Emergency actions must be fully justified

Respond in JSON format:
{{
  "risk_score": <0-100>,
  "decision": "<HOLD|MONITOR|EXIT>",
  "reasoning": "<detailed explanation>",
  "confidence": <0-100>
}}"""

        # Configure Gemini
        if config.gemini_api_key:
            genai.configure(api_key=config.gemini_api_key)
        else:
            # Try environment variable
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY not configured")
            genai.configure(api_key=api_key)
        
        model = genai.GenerativeModel(config.gemini_model)
        
        # Generate analysis
        response = model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Parse JSON response
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        analysis = json.loads(response_text)
        
        # Update state with AI decision
        state.current_risk_score = int(analysis["risk_score"])
        state.decision = analysis["decision"]
        
        # Store reasoning for Guardrail validation
        setattr(state, 'analyst_reasoning', analysis.get('reasoning', ''))
        setattr(state, 'analyst_confidence', analysis.get('confidence', 50))
        
        analysis_msg = (
            f"[{timestamp}] ANALYST: Risk={state.current_risk_score}/100, "
            f"Decision={state.decision}, Confidence={analysis.get('confidence', 0)}%, "
            f"Reasoning: {analysis['reasoning']}"
        )
        state.logs.append(analysis_msg)
        logger.info(analysis_msg)
        
        return state
        
    except Exception as e:
        error_msg = f"[{timestamp}] ANALYST ERROR: {e}"
        state.logs.append(error_msg)
        logger.error(error_msg, exc_info=True)
        
        # Fallback to rule-based logic
        if len(state.price_history) >= 3:
            recent_prices = state.price_history[-3:]
            price_change = (recent_prices[-1] - recent_prices[0]) / recent_prices[0]
            
            if price_change <= -config.gradual_risk_threshold:
                state.current_risk_score = 75
                state.decision = "EXIT"
                setattr(state, 'analyst_reasoning', f"Rule-based fallback: {price_change*100:.2f}% drop detected over 3 samples")
                state.logs.append(f"[{timestamp}] ANALYST: Fallback to rule-based (drop={price_change*100:.2f}%)")
        
        return state


# ============================================================================
# NODE: GUARDRAIL (Rule Validation)
# ============================================================================

def guardrail_node(state: GuardianState, config: GuardianConfig, guardrail: ExecutionGuardrail) -> GuardianState:
    """Guardrail node: Validates decisions against safety rules with TEE attestation requirement.
    
    This is the "Sieve" that prevents catastrophic mistakes.
    Mandatory validations:
    1. Wallet address must be in SAFE_LIST
    2. AI reasoning must be >50 characters
    3. TEE attestation hash must be valid
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Skip if not attempting exit
    if state.decision != "EXIT":
        state.logs.append(f"[{timestamp}] GUARDRAIL: No action needed (decision={state.decision})")
        return state
    
    try:
        # Get current TEE attestation
        tee_evidence = get_system_attestation()
        
        # Enhanced validation using ExecutionGuardrail
        action_data = {
            "target_address": config.emergency_recipient,
            "amount": config.emergency_amount_xpl,
            "reasoning": getattr(state, 'analyst_reasoning', ''),
            "tee_attestation_hash": tee_evidence.get('enclave_measurement', ''),
            "confidence": getattr(state, 'analyst_confidence', 0)
        }
        
        validation_result = guardrail.validate_action(action_data)
        
        if not validation_result.is_safe:
            # Block the action and send ALERT to WebSocket
            state.decision = "MONITOR"
            
            # Log blocked reasons
            for reason in validation_result.blocked_reasons:
                state.logs.append(f"[{timestamp}] GUARDRAIL: BLOCKED - {reason}")
                logger.warning(f"Guardrail blocked action: {reason}")
            
            # Send ALERT message through WebSocket
            alert_message = {
                "message_type": "alert",
                "data": {
                    "severity": "critical",
                    "message": f"[SECURITY ALERT] Guardrail blocked execution: {'; '.join(validation_result.blocked_reasons)}",
                    "blocked_reasons": validation_result.blocked_reasons,
                    "tee_status": tee_evidence.get('status', 'UNKNOWN'),
                    "timestamp": timestamp
                },
                "timestamp": datetime.now().isoformat()
            }
            
            logger.critical(f"SECURITY ALERT: {alert_message.get('data', {}).get('message', 'Unknown alert')}")
            
            return state
        
        # All checks passed - log secure execution granted
        state.logs.append(f"[{timestamp}] GUARDRAIL: [SECURE_EXECUTION_GRANTED] All validations passed")
        state.logs.append(f"[{timestamp}] GUARDRAIL: TEE Status: {tee_evidence.get('status', 'UNKNOWN')}")
        logger.info("SECURE_EXECUTION_GRANTED - Guardrail validation successful")
        return state
        
    except Exception as e:
        error_msg = f"[{timestamp}] GUARDRAIL ERROR: {e}"
        state.logs.append(error_msg)
        logger.error(error_msg, exc_info=True)
        
        # Fail-safe: block action on error
        state.decision = "MONITOR"
        return state


# ============================================================================
# NODE: EXECUTOR (Emergency Transfer)
# ============================================================================

def executor_node(
    state: GuardianState, 
    executor: PlasmaExecutor, 
    config: GuardianConfig
) -> GuardianState:
    """Executor node: Performs emergency asset transfer on Plasma L2.
    
    This is the "Hands" of FlareGuardian - taking protective action.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Only execute if decision is EXIT
    if state.decision != "EXIT":
        state.logs.append(f"[{timestamp}] EXECUTOR: Skipped (decision={state.decision})")
        return state
    
    try:
        # Execute emergency transfer
        tx_hash = executor.send_emergency_transfer(
            to_address=config.emergency_recipient,
            amount=config.emergency_amount_xpl
        )
        
        state.emergency_transfer_tx = tx_hash
        
        success_msg = (
            f"[{timestamp}] EXECUTOR: Emergency transfer executed! "
            f"Tx: {tx_hash}, Amount: {config.emergency_amount_xpl} XPL, "
            f"Recipient: {config.emergency_recipient[:10]}..."
        )
        state.logs.append(success_msg)
        logger.critical(success_msg)
        
        return state
        
    except Exception as e:
        error_msg = f"[{timestamp}] EXECUTOR ERROR: {e}"
        state.logs.append(error_msg)
        logger.error(error_msg, exc_info=True)
        return state


# ============================================================================
# LANGGRAPH ORCHESTRATION
# ============================================================================

class FlareGuardianSwarm:
    """LangGraph-orchestrated multi-agent swarm for FlareGuardian with TEE protection."""
    
    def __init__(self, config: GuardianConfig, private_key: Optional[str] = None):
        """Initialize FlareGuardian swarm.
        
        Args:
            config: Guardian configuration.
            private_key: Private key for Plasma executor (optional, for read-only mode).
        """
        self.config = config
        self.oracle = FlareOracle()
        self.executor = PlasmaExecutor(private_key=private_key) if private_key else None
        self.guardrail = ExecutionGuardrail()
        self.last_attestation = None
        
        # Build LangGraph
        self.graph = self._build_graph()
        
        logger.info("FlareGuardian Swarm initialized with TEE protection")
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph with fast-track bypass logic."""
        
        # Define state type for LangGraph (use dict interface)
        workflow = StateGraph(dict)
        
        # Add nodes
        workflow.add_node("sentry", self._sentry_wrapper)
        workflow.add_node("analyst", self._analyst_wrapper)
        workflow.add_node("guardrail", self._guardrail_wrapper)
        workflow.add_node("executor", self._executor_wrapper)
        
        # Set entry point
        workflow.set_entry_point("sentry")
        
        # CRITICAL: Conditional routing with fast-track bypass
        workflow.add_conditional_edges(
            "sentry",
            self._route_after_sentry,
            {
                "fast_track": "executor",  # Bypass analyst & guardrail
                "normal": "analyst"
            }
        )
        
        workflow.add_edge("analyst", "guardrail")
        
        workflow.add_conditional_edges(
            "guardrail",
            self._route_after_guardrail,
            {
                "execute": "executor",
                "end": END
            }
        )
        
        workflow.add_edge("executor", END)
        
        return workflow.compile()
    
    # Node wrappers (convert between dict and Pydantic)
    
    def _sentry_wrapper(self, state_dict: dict) -> dict:
        """Wrapper for sentry node."""
        state = GuardianState(**state_dict)
        state = sentry_node(state, self.oracle, self.config)
        return state.model_dump()
    
    def _analyst_wrapper(self, state_dict: dict) -> dict:
        """Wrapper for analyst node."""
        state = GuardianState(**state_dict)
        state = analyst_node(state, self.config)
        return state.model_dump()
    
    def _guardrail_wrapper(self, state_dict: dict) -> dict:
        """Wrapper for guardrail node."""
        state = GuardianState(**state_dict)
        state = guardrail_node(state, self.config, self.guardrail)
        return state.model_dump()
    
    def _executor_wrapper(self, state_dict: dict) -> dict:
        """Wrapper for executor node."""
        state = GuardianState(**state_dict)
        if self.executor:
            state = executor_node(state, self.executor, self.config)
        else:
            state.logs.append("[EXECUTOR] Skipped - no private key configured (read-only mode)")
        return state.model_dump()
    
    # Routing functions
    
    def _route_after_sentry(self, state_dict: dict) -> Literal["fast_track", "normal"]:
        """Route after sentry: fast-track bypass if instant crash detected."""
        state = GuardianState(**state_dict)
        return "fast_track" if state.fast_track_triggered else "normal"
    
    def _route_after_guardrail(self, state_dict: dict) -> Literal["execute", "end"]:
        """Route after guardrail: execute if EXIT approved."""
        state = GuardianState(**state_dict)
        return "execute" if state.decision == "EXIT" else "end"
    
    def run_cycle(self, initial_state: Optional[GuardianState] = None) -> GuardianState:
        """Run one complete monitoring cycle.
        
        Args:
            initial_state: Optional starting state (for testing/continuation).
            
        Returns:
            Final state after cycle completion.
        """
        if initial_state is None:
            initial_state = GuardianState()
        
        # Execute graph
        final_state_dict = self.graph.invoke(initial_state.model_dump())
        final_state = GuardianState(**final_state_dict)
        
        return final_state
    
    async def run_with_thoughts(self, initial_state: Optional[GuardianState] = None):
        """Run the swarm and yield thoughts during execution."""
        if initial_state is None:
            initial_state = GuardianState()
        
        # Yield initial state
        yield {
            "agent_name": "Guardian_Swarm",
            "message_type": "thought",
            "data": {"content": "Starting FlareGuardian monitoring cycle...", "status": "started"},
            "timestamp": datetime.now().isoformat()
        }
        
        # Execute sentry node
        yield {
            "agent_name": "SENTRY",
            "message_type": "thought",
            "data": {"content": "Monitoring FTSO price feed..."},
            "timestamp": datetime.now().isoformat()
        }
        
        state_dict = initial_state.model_dump()
        state_dict = self._sentry_wrapper(state_dict)
        
        # Check if fast-track was triggered
        state = GuardianState(**state_dict)
        if state.fast_track_triggered:
            yield {
                "agent_name": "SENTRY",
                "message_type": "alert",
                "data": {"content": "Fast-track triggered! Instant crash detected.", "severity": "critical"},
                "timestamp": datetime.now().isoformat()
            }
            
            # Proceed directly to executor
            yield {
                "agent_name": "EXECUTOR",
                "message_type": "thought",
                "data": {"content": "Executing emergency transfer..."},
                "timestamp": datetime.now().isoformat()
            }
            
            if self.executor:
                state_dict = self._executor_wrapper(state_dict)
            else:
                state.logs.append("[EXECUTOR] Skipped - no private key configured (read-only mode)")
            
            yield {
                "agent_name": "EXECUTOR",
                "message_type": "result",
                "data": {"content": "Emergency transfer completed.", "status": "completed"},
                "timestamp": datetime.now().isoformat()
            }
        else:
            # Continue with normal flow
            yield {
                "agent_name": "ANALYST",
                "message_type": "thought",
                "data": {"content": "Analyzing price trends with Gemini AI..."},
                "timestamp": datetime.now().isoformat()
            }
            
            state_dict = self._analyst_wrapper(state_dict)
            
            yield {
                "agent_name": "GUARDRAIL",
                "message_type": "thought",
                "data": {"content": "Validating decision against safety rules..."},
                "timestamp": datetime.now().isoformat()
            }
            
            state_dict = self._guardrail_wrapper(state_dict)
            state = GuardianState(**state_dict)
            
            if state.decision == "EXIT":
                yield {
                    "agent_name": "EXECUTOR",
                    "message_type": "thought",
                    "data": {"content": "Executing emergency transfer..."},
                    "timestamp": datetime.now().isoformat()
            }
            
            if self.executor:
                state_dict = self._executor_wrapper(state_dict)
            
            yield {
                "agent_name": "Guardian_Swarm",
                "message_type": "result",
                "data": {"content": "Monitoring cycle complete.", "status": "completed"},
                "timestamp": datetime.now().isoformat()
            }
        
        final_state = GuardianState(**state_dict)
        yield {
            "agent_name": "Guardian_Swarm",
            "message_type": "final_state",
            "data": self.get_reasoning_json(final_state),
            "timestamp": datetime.now().isoformat()
        }

    def get_reasoning_json(self, state: GuardianState) -> dict:
        """Format state as reasoning JSON for UI display.
        
        Args:
            state: Current guardian state.
            
        Returns:
            Dictionary suitable for JSON serialization.
        """
        return {
            "timestamp": datetime.now().isoformat(),
            "price_history": state.price_history,
            "current_price": state.price_history[-1] if state.price_history else None,
            "risk_score": state.current_risk_score,
            "decision": state.decision,
            "fast_track_triggered": state.fast_track_triggered,
            "emergency_tx": state.emergency_transfer_tx,
            "logs": state.logs
        }
