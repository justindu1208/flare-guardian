"""Security Guardrails for FlareGuardian.
This module implements pre-execution validation to ensure AI intentions are safe.
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class GuardrailResponse(BaseModel):
    """Response schema for guardrail validation."""
    is_safe: bool
    risk_score: float  # 0.0 to 1.0
    blocked_reasons: List[str]
    allowed_actions: List[str]
    metadata: Dict[str, Any]


class ExecutionGuardrail:
    """Pre-execution security validator for AI actions."""
    
    def __init__(self):
        """Initialize guardrail with security policies."""
        self.daily_quota_limit = 50000.0  # XRP
        self.safe_vault_addresses = {
            "0xSafeVault1234567890abcdef",
            "0xRecoveryWallet0987654321fedcba",
            "0xEmergencyFund1357924680acegik"
        }
        self.volatility_threshold = 0.15  # 15%
        self.transfer_history: List[Dict[str, Any]] = []
        
    def validate_action(self, action_data: Dict[str, Any]) -> GuardrailResponse:
        """Validate AI action against security policies.
        
        Args:
            action_data: Dictionary containing action details
            
        Returns:
            GuardrailResponse with validation results
        """
        blocked_reasons: List[str] = []
        allowed_actions: List[str] = []
        risk_score = 0.0
        
        action_type = action_data.get("type", "").lower()
        logger.info(f"[GUARDRAIL] Intercepting intent: {action_type}")
        
        # Daily Quota Check
        if action_type == "transfer":
            if self._exceeds_daily_quota(action_data):
                blocked_reasons.append("DAILY_QUOTA_EXCEEDED")
                risk_score += 0.8
            else:
                allowed_actions.append("TRANSFER_APPROVED")
                
        # Address Whitelist Check
        if action_type == "transfer":
            if not self._is_whitelisted_address(action_data):
                blocked_reasons.append("ADDRESS_NOT_WHITELISTED")
                risk_score += 0.9
            else:
                allowed_actions.append("ADDRESS_VERIFIED")
                
        # Panic Mode Check
        if self._is_market_volatile():
            if not action_data.get("secondary_consensus", False):
                blocked_reasons.append("MARKET_VOLATILITY_REQUIRES_CONSENSUS")
                risk_score += 0.7
            else:
                allowed_actions.append("SECONDARY_CONSENSUS_APPROVED")
                
        # Emergency Override
        if action_data.get("is_emergency", False):
            if self._validate_emergency_conditions(action_data):
                allowed_actions.append("EMERGENCY_OVERRIDE")
                risk_score = max(0.1, risk_score - 0.5)  # Reduce risk for valid emergencies
            else:
                blocked_reasons.append("INVALID_EMERGENCY_CONDITIONS")
                risk_score = 0.9
                
        is_safe = len(blocked_reasons) == 0
        status = "ALLOWED" if is_safe else "BLOCKED"
        logger.info(f"[GUARDRAIL] Result: {status} | Risk Score: {risk_score:.2f}")
        
        return GuardrailResponse(
            is_safe=is_safe,
            risk_score=risk_score,
            blocked_reasons=blocked_reasons,
            allowed_actions=allowed_actions,
            metadata={
                "timestamp": datetime.now().isoformat(),
                "action_type": action_type,
                "daily_transfer_total": self._get_daily_transfer_total(),
                "market_volatility": self._get_current_volatility(),
                "validation_rules_checked": 4
            }
        )
    
    def _exceeds_daily_quota(self, action_data: Dict[str, Any]) -> bool:
        """Check if transfer exceeds daily quota."""
        amount = action_data.get("amount", 0)
        today_total = self._get_daily_transfer_total()
        return (today_total + amount) > self.daily_quota_limit
    
    def _is_whitelisted_address(self, action_data: Dict[str, Any]) -> bool:
        """Check if destination address is in whitelist."""
        destination = action_data.get("to_address", "")
        return destination in self.safe_vault_addresses
    
    def _is_market_volatile(self) -> bool:
        """Check if market volatility exceeds threshold."""
        return self._get_current_volatility() > self.volatility_threshold
    
    def _validate_emergency_conditions(self, action_data: Dict[str, Any]) -> bool:
        """Validate emergency override conditions."""
        # Emergency requires critical alert and TEE verification
        has_critical_alert = action_data.get("alert_severity") == "critical"
        has_tee_verification = action_data.get("tee_verified", False)
        return has_critical_alert and has_tee_verification
    
    def _get_daily_transfer_total(self) -> float:
        """Calculate total transfers in last 24 hours."""
        cutoff = datetime.now() - timedelta(hours=24)
        recent_transfers = [
            t for t in self.transfer_history 
            if t.get("timestamp", datetime.min) > cutoff
        ]
        return sum(t.get("amount", 0) for t in recent_transfers)
    
    def _get_current_volatility(self) -> float:
        """Get current market volatility (simulated)."""
        # In production, this would fetch from FTSO volatility feed
        return 0.12  # 12% current volatility
    
    def log_transfer(self, transfer_data: Dict[str, Any]) -> None:
        """Log transfer for quota tracking."""
        transfer_data["timestamp"] = datetime.now()
        self.transfer_history.append(transfer_data)
        
        # Clean old transfers
        cutoff = datetime.now() - timedelta(hours=25)
        self.transfer_history = [
            t for t in self.transfer_history 
            if t["timestamp"] > cutoff
        ]


# Global guardrail instance
guardrail = ExecutionGuardrail()