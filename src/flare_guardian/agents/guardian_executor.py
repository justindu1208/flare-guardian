"""Guardian Executor Agent for FlareGuardian.

Performs emergency asset transfers on Plasma L2.
"""

from typing import Dict, Any, List
import logging
from datetime import datetime
from flare_guardian.agents.base import BaseAgent
from flare_guardian.blockchain.plasma_client import PlasmaExecutor

logger = logging.getLogger(__name__)


class GuardianExecutor(BaseAgent):
    """Executor agent: Performs emergency asset transfer on Plasma L2."""
    
    def __init__(self, private_key: str = None):
        super().__init__(name="EXECUTOR", agent_type="execution")
        self.executor = PlasmaExecutor(private_key=private_key) if private_key else None
    
    @property
    def system_prompt(self) -> str:
        return """You are the EXECUTOR agent for FlareGuardian. Your role is to execute emergency transfers and protective actions when authorized by the decision-making agents."""
    
    @property
    def tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "send_emergency_transfer",
                "description": "Send emergency asset transfer on Plasma L2",
                "parameters": {
                    "to_address": {"type": "string", "description": "Recipient address"},
                    "amount": {"type": "number", "description": "Amount to transfer"},
                    "asset": {"type": "string", "description": "Asset to transfer"}
                },
                "returns": {"type": "object", "description": "Transaction details"}
            }
        ]
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute emergency transfer if decision is EXIT."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Only execute if decision is EXIT
        decision = state.get('decision', 'HOLD')
        if decision != "EXIT":
            state.setdefault('logs', []).append(f"[{timestamp}] EXECUTOR: Skipped (decision={decision})")
            return state
        
        try:
            if not self.executor:
                state.setdefault('logs', []).append(f"[{timestamp}] EXECUTOR: Skipped - no private key configured (read-only mode)")
                logger.warning("Executor skipped - no private key configured")
                return state
            
            # Get emergency recipient and amount from state or defaults
            emergency_recipient = state.get('emergency_recipient', '0x0000000000000000000000000000000000000000')
            emergency_amount = state.get('emergency_amount', 0.01)  # Default 0.01 XPL
            
            # Execute emergency transfer
            tx_hash = self.executor.send_emergency_transfer(
                to_address=emergency_recipient,
                amount=emergency_amount
            )
            
            state['emergency_transfer_tx'] = tx_hash
            
            success_msg = (
                f"[{timestamp}] EXECUTOR: Emergency transfer executed! "
                f"Tx: {tx_hash}, Amount: {emergency_amount} XPL, "
                f"Recipient: {emergency_recipient[:10]}..."
            )
            state.setdefault('logs', []).append(success_msg)
            logger.critical(success_msg)
            
            self.record_thought(
                "action",
                f"Emergency transfer executed: {tx_hash}",
                metadata={
                    "tx_hash": tx_hash,
                    "amount": emergency_amount,
                    "recipient": emergency_recipient
                }
            )
            
            return state
            
        except Exception as e:
            error_msg = f"[{timestamp}] EXECUTOR ERROR: {e}"
            state.setdefault('logs', []).append(error_msg)
            logger.error(error_msg, exc_info=True)
            
            self.record_thought(
                "error",
                f"Executor error: {str(e)}",
                metadata={"error": str(e)}
            )
            
            return state