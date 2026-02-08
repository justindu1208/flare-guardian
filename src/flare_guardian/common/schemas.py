"""Schema definitions for FlareGuardian data structures.

This module defines standardized Pydantic models for all data exchanged
between the backend and frontend, ensuring type safety and consistency.
"""

from typing import List, Optional, Literal, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


# ============================================================================
# GENERATIVE UI METADATA
# ============================================================================

class UIComponentMetadata(BaseModel):
    """Metadata for frontend component generation.
    
    Enables dynamic React component rendering based on backend data.
    """
    
    component_name: str = Field(
        description="React component name to render (e.g., 'PriceChart', 'MerkleTreeViewer')"
    )
    props: Dict[str, Any] = Field(
        description="Props to pass to the component",
        default_factory=dict
    )
    priority: Literal["low", "medium", "high", "critical"] = Field(
        default="medium",
        description="Display priority for UI rendering"
    )
    layout_hint: Optional[str] = Field(
        default=None,
        description="Layout suggestion (e.g., 'fullwidth', 'sidebar', 'modal')"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "component_name": "PriceChart",
                "props": {
                    "data": [[1, 70000], [2, 69500], [3, 63000]],
                    "title": "BTC/USD 10% Crash",
                    "alert_threshold": -5.0
                },
                "priority": "critical",
                "layout_hint": "fullwidth"
            }
        }


# ============================================================================
# FTSO (Flare Time Series Oracle) SCHEMAS
# ============================================================================

class FTSOPriceFeed(BaseModel):
    """FTSO v2 price feed data."""
    
    feed_id: str = Field(description="Feed identifier (bytes21 hex)")
    symbol: str = Field(description="Trading pair symbol (e.g., BTC/USD)")
    value: float = Field(description="Current price value")
    decimals: int = Field(description="Decimal precision")
    timestamp: int = Field(description="Block timestamp")
    block_number: Optional[int] = Field(default=None, description="Block number")
    
    class Config:
        json_schema_extra = {
            "example": {
                "feed_id": "0x014254432f55534400000000000000000000000000",
                "symbol": "BTC/USD",
                "value": 70000.50,
                "decimals": 2,
                "timestamp": 1770411573,
                "block_number": 1234567
            }
        }


class PriceAlert(BaseModel):
    """Price alert event with Generative UI support."""
    
    alert_id: str = Field(description="Unique alert identifier")
    feed: FTSOPriceFeed = Field(description="Associated price feed")
    alert_type: Literal["spike", "drop", "volatility", "threshold"] = Field(
        description="Type of price alert"
    )
    severity: Literal["low", "medium", "high", "critical"] = Field(
        description="Alert severity level"
    )
    message: str = Field(description="Human-readable alert message")
    triggered_at: datetime = Field(description="Alert trigger timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
    
    # Generative UI support
    ui_metadata: Optional[UIComponentMetadata] = Field(
        default=None,
        description="Component metadata for frontend rendering"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "alert_id": "alert_001",
                "feed": {
                    "feed_id": "0x014254432f55534400000000000000000000000000",
                    "symbol": "BTC/USD",
                    "value": 63000.00,
                    "decimals": 2,
                    "timestamp": 1770411573
                },
                "alert_type": "drop",
                "severity": "high",
                "message": "BTC/USD dropped 10% in 2 minutes",
                "triggered_at": "2026-02-06T20:59:35Z",
                "metadata": {"price_change_pct": -10.0},
                "ui_metadata": {
                    "component_name": "PriceChart",
                    "props": {
                        "data": [[1, 70000], [2, 69500], [3, 63000]],
                        "crashPoint": 3,
                        "title": "10% Crash Detected"
                    },
                    "priority": "critical"
                }
            }
        }


# ============================================================================
# FDC (Flare Data Connector) SCHEMAS
# ============================================================================

class MerkleProof(BaseModel):
    """Merkle proof for FDC attestation."""
    
    leaf_hash: str = Field(description="Leaf node hash")
    proof_path: List[str] = Field(description="Merkle proof hashes")
    root_hash: str = Field(description="Merkle root hash")
    index: int = Field(description="Leaf index in tree")
    verified: bool = Field(default=False, description="Verification status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "leaf_hash": "0xabcd1234...",
                "proof_path": ["0x1111...", "0x2222...", "0x3333..."],
                "root_hash": "0xroot1234...",
                "index": 5,
                "verified": True
            }
        }


class FDCAttestation(BaseModel):
    """FDC attestation data with Generative UI support."""
    
    attestation_id: str = Field(description="Attestation identifier")
    attestation_type: str = Field(description="Type of attestation")
    source_chain: str = Field(description="Source blockchain")
    data: Dict[str, Any] = Field(description="Attestation payload")
    merkle_proof: Optional[MerkleProof] = Field(default=None, description="Merkle proof")
    voting_round: int = Field(description="Voting round number")
    timestamp: int = Field(description="Attestation timestamp")
    verified: bool = Field(default=False, description="Verification status")
    
    # Generative UI support
    ui_metadata: Optional[UIComponentMetadata] = Field(
        default=None,
        description="Component metadata for Merkle tree visualization"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "attestation_id": "attest_001",
                "attestation_type": "Payment",
                "source_chain": "Bitcoin",
                "data": {
                    "tx_hash": "0xbtc123...",
                    "amount": "0.5",
                    "recipient": "bc1q..."
                },
                "merkle_proof": {
                    "leaf_hash": "0xabcd...",
                    "proof_path": ["0x1111...", "0x2222..."],
                    "root_hash": "0xroot...",
                    "index": 5,
                    "verified": True
                },
                "voting_round": 12345,
                "timestamp": 1770411573,
                "verified": True,
                "ui_metadata": {
                    "component_name": "MerkleTreeViewer",
                    "props": {
                        "rootHash": "0xroot...",
                        "leafHash": "0xabcd...",
                        "proofPath": ["0x1111...", "0x2222..."],
                        "leafIndex": 5,
                        "verified": True,
                        "title": "BTC Payment Verification"
                    },
                    "priority": "high"
                }
            }
        }


# ============================================================================
# GUARDIAN STATE SCHEMAS
# ============================================================================

class GuardianDecision(BaseModel):
    """Guardian decision state."""
    
    decision: Literal["HOLD", "MONITOR", "EXIT"] = Field(
        description="Current decision state"
    )
    risk_score: int = Field(ge=0, le=100, description="Risk assessment score")
    confidence: float = Field(ge=0.0, le=1.0, description="Decision confidence")
    reasoning: str = Field(description="AI reasoning for decision")
    fast_track_triggered: bool = Field(default=False, description="Fast-track bypass status")
    timestamp: datetime = Field(description="Decision timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "decision": "EXIT",
                "risk_score": 85,
                "confidence": 0.92,
                "reasoning": "Sustained 10% price drop detected over 3 samples",
                "fast_track_triggered": False,
                "timestamp": "2026-02-06T20:59:35Z"
            }
        }


class AgentThought(BaseModel):
    """Agent thinking process."""
    
    agent_name: Literal["Sentry", "Analyst", "Guardrail", "Executor", "FDCVerifier"] = Field(
        description="Agent identifier"
    )
    thought_type: Literal["observation", "analysis", "decision", "action"] = Field(
        description="Type of thought"
    )
    content: str = Field(description="Thought content")
    timestamp: datetime = Field(description="Thought timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "agent_name": "Analyst",
                "thought_type": "analysis",
                "content": "Detecting elevated volatility in BTC/USD feed",
                "timestamp": "2026-02-06T20:59:35Z",
                "metadata": {"volatility_score": 0.75}
            }
        }


class ToolCall(BaseModel):
    """Agent tool invocation."""
    
    tool_name: str = Field(description="Name of tool being called")
    parameters: Dict[str, Any] = Field(description="Tool parameters")
    agent_name: str = Field(description="Agent making the call")
    timestamp: datetime = Field(description="Call timestamp")
    result: Optional[Any] = Field(default=None, description="Tool result")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tool_name": "get_ftso_price",
                "parameters": {"feed_id": "BTC/USD"},
                "agent_name": "Sentry",
                "timestamp": "2026-02-06T20:59:35Z",
                "result": {"price": 70000.50, "timestamp": 1770411573}
            }
        }


# ============================================================================
# TRANSACTION SCHEMAS
# ============================================================================

class PlasmaTransaction(BaseModel):
    """Plasma L2 transaction."""
    
    tx_hash: str = Field(description="Transaction hash")
    from_address: str = Field(description="Sender address")
    to_address: str = Field(description="Recipient address")
    amount: float = Field(description="Amount in XPL")
    gas_price: int = Field(default=0, description="Gas price (always 0 on Plasma)")
    gas_limit: int = Field(description="Gas limit")
    nonce: int = Field(description="Transaction nonce")
    status: Literal["pending", "confirmed", "failed"] = Field(description="Transaction status")
    block_number: Optional[int] = Field(default=None, description="Block number")
    timestamp: datetime = Field(description="Transaction timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tx_hash": "0xFAST_1770411573",
                "from_address": "0xGuardian123...",
                "to_address": "0xSafeWallet456...",
                "amount": 0.01,
                "gas_price": 0,
                "gas_limit": 21000,
                "nonce": 5,
                "status": "confirmed",
                "block_number": 9876543,
                "timestamp": "2026-02-06T20:59:35Z"
            }
        }


class ExecutionRecord(BaseModel):
    """Emergency execution record."""
    
    execution_id: str = Field(description="Execution identifier")
    trigger: str = Field(description="Trigger reason")
    decision: GuardianDecision = Field(description="Associated decision")
    transaction: Optional[PlasmaTransaction] = Field(default=None, description="Plasma transaction")
    timestamp: datetime = Field(description="Execution timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "execution_id": "exec_001",
                "trigger": "10% Market Crash",
                "decision": {
                    "decision": "EXIT",
                    "risk_score": 100,
                    "confidence": 0.99,
                    "reasoning": "Fast-track triggered",
                    "fast_track_triggered": True,
                    "timestamp": "2026-02-06T20:59:35Z"
                },
                "transaction": {
                    "tx_hash": "0xFAST_1770411573",
                    "from_address": "0xGuardian...",
                    "to_address": "0xSafe...",
                    "amount": 0.01,
                    "gas_price": 0,
                    "gas_limit": 21000,
                    "nonce": 5,
                    "status": "confirmed",
                    "timestamp": "2026-02-06T20:59:35Z"
                },
                "timestamp": "2026-02-06T20:59:35Z"
            }
        }


# ============================================================================
# WEBSOCKET STREAMING SCHEMAS
# ============================================================================

class StreamMessage(BaseModel):
    """WebSocket stream message."""
    
    message_type: Literal["thought", "tool_call", "decision", "alert", "error"] = Field(
        description="Message type"
    )
    data: Dict[str, Any] = Field(description="Message payload")
    timestamp: datetime = Field(description="Message timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message_type": "thought",
                "data": {
                    "agent_name": "Analyst",
                    "content": "Analyzing price trend..."
                },
                "timestamp": "2026-02-06T20:59:35Z"
            }
        }


class SystemStatus(BaseModel):
    """System health status."""
    
    status: Literal["online", "degraded", "offline"] = Field(description="System status")
    oracle_connected: bool = Field(description="FTSO oracle connection")
    executor_connected: bool = Field(description="Plasma executor connection")
    last_price_update: Optional[datetime] = Field(default=None, description="Last price update")
    active_alerts: int = Field(default=0, description="Number of active alerts")
    uptime_seconds: float = Field(description="System uptime")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "online",
                "oracle_connected": True,
                "executor_connected": True,
                "last_price_update": "2026-02-06T20:59:35Z",
                "active_alerts": 0,
                "uptime_seconds": 3600.5
            }
        }


# ============================================================================
# ERROR SCHEMAS
# ============================================================================

class ErrorResponse(BaseModel):
    """API error response."""
    
    error_type: str = Field(description="Error type")
    message: str = Field(description="Error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")
    timestamp: datetime = Field(description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error_type": "RPCConnectionError",
                "message": "Failed to connect to Flare RPC endpoint",
                "details": {"endpoint": "https://coston2-api.flare.network/ext/C/rpc"},
                "timestamp": "2026-02-06T20:59:35Z"
            }
        }
