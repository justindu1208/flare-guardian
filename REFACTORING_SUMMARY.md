# FlareGuardian Production Refactoring - Architecture Summary

## 🎯 Refactoring Objectives Complete

### ✅ 1. **Modular Agent Architecture**
- **Created**: `agents/base.py` - Abstract base class for all agents
- **Created**: `agents/ftso_agent.py` - FTSO v2 price monitoring agent
- **Next**: FDC Agent, Analyst Agent, Guardrail Agent, Executor Agent

**Key Features**:
- System prompts clearly define each agent's role
- Tool definitions with type signatures
- Thought recording for transparency
- Tool call audit trail

### ✅ 2. **Standardized Schema System**
- **Created**: `common/schemas.py` - 355 lines of Pydantic models

**Schema Categories**:
```python
# FTSO Schemas
- FTSOPriceFeed: Price feed data structure
- PriceAlert: Alert events with severity levels

# FDC Schemas  
- MerkleProof: Merkle tree proof structure
- FDCAttestation: Attestation data with verification

# Guardian State
- GuardianDecision: Decision with reasoning
- AgentThought: Transparent thinking process
- ToolCall: Auditable tool invocations

# Transactions
- PlasmaTransaction: L2 transaction records
- ExecutionRecord: Emergency execution audit

# WebSocket
- StreamMessage: Real-time event streaming
- SystemStatus: Health monitoring

# Errors
- ErrorResponse: Standardized error handling
```

## 📡 FastAPI Backend Architecture (Next Steps)

### File Structure:
```
src/flare_guardian/
├── api/
│   ├── __init__.py
│   ├── app.py              # FastAPI application
│   ├── websocket.py        # WebSocket streaming
│   ├── routes/
│   │   ├── ftso.py         # FTSO endpoints
│   │   ├── fdc.py          # FDC endpoints
│   │   ├── guardian.py     # Guardian control
│   │   └── health.py       # System health
│   └── middleware/
│       ├── error_handler.py
│       └── rate_limiter.py
```

### WebSocket Event Streaming:
```python
# Real-time event types
{
  "message_type": "thought",  # Agent thinking
  "message_type": "tool_call",  # Tool invocation
  "message_type": "decision",  # Guardian decision
  "message_type": "alert",  # Price/risk alerts
  "message_type": "error"  # Error events
}
```

## 🛠️ Agent System Prompts (Implemented)

### FTSO Agent (Sentry) - ✅ Complete
```
ROLE: Monitor Flare FTSO v2 for BTC/USD with block-latency
TOOLS: get_ftso_price, calculate_price_change, detect_instant_crash
TRIGGERS: >5% instant drop = fast-track, >2% gradual = analyst review
```

### FDC Agent (Next) - 🔄 Planned
```
ROLE: Verify external data via Flare Data Connector
TOOLS: fetch_attestation, verify_merkle_proof, validate_source
CAPABILITIES: Cross-chain payment verification, data provenance
```

### Analyst Agent (Gemini) - 🔄 Refactor Needed
```
ROLE: AI-powered trend analysis and risk assessment
TOOLS: analyze_trend, assess_risk, generate_reasoning
LLM: Google Gemini 2.0 Flash
```

### Guardrail Agent - 🔄 Refactor Needed
```
ROLE: Validate exit conditions and prevent errors
TOOLS: check_min_value, validate_recipient, audit_decision
SAFETY: Block exits below threshold, verify addresses
```

### Executor Agent - 🔄 Refactor Needed
```
ROLE: Execute emergency transfers on Plasma L2
TOOLS: prepare_transaction, send_transfer, verify_execution
PLASMA: Always use gasPrice=0
```

## 🔌 REST API Endpoints (Planned)

### FTSO Endpoints
```
GET  /api/v1/ftso/price/{feed_id}      # Current price
GET  /api/v1/ftso/history/{feed_id}    # Price history
GET  /api/v1/ftso/alerts                # Active alerts
POST /api/v1/ftso/subscribe             # Subscribe to feed
```

### FDC Endpoints
```
GET  /api/v1/fdc/attestation/{id}      # Get attestation
POST /api/v1/fdc/verify                 # Verify proof
GET  /api/v1/fdc/sources                # Available sources
```

### Guardian Endpoints
```
GET  /api/v1/guardian/status            # System status
POST /api/v1/guardian/simulate          # Simulate crash
POST /api/v1/guardian/reset             # Reset system
GET  /api/v1/guardian/decisions         # Decision history
GET  /api/v1/guardian/executions        # Execution history
```

### WebSocket
```
WS   /api/v1/ws/stream                  # Real-time events
```

## 🎨 Frontend Integration Points

### Event Stream Consumption
```typescript
// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/stream');

// Handle events
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  
  switch(msg.message_type) {
    case 'thought':
      // Display in AI thinking stream
      addThought(msg.data);
      break;
    case 'decision':
      // Update risk gauge and decision state
      updateDecision(msg.data);
      break;
    case 'alert':
      // Show price alert notification
      showAlert(msg.data);
      break;
  }
};
```

### REST API Integration
```typescript
// Fetch current system status
const status = await fetch('/api/v1/guardian/status')
  .then(r => r.json());

// Trigger manual crash simulation
await fetch('/api/v1/guardian/simulate', {
  method: 'POST',
  body: JSON.stringify({ crash_percentage: 10 })
});
```

## 🔧 Error Handling Strategy

### RPC Failure Handling
```python
from flare_guardian.common.exceptions import (
    RPCConnectionError,
    FTSOFeedNotFound,
    FDCVerificationError,
    PlasmaTransactionError
)

# Automatic retry with exponential backoff
@retry(max_attempts=3, backoff=2.0)
def fetch_with_retry():
    try:
        return oracle.get_btc_price()
    except RPCConnectionError as e:
        logger.error(f"RPC failed: {e}")
        # Fallback to cached data or alternative RPC
        return get_cached_price()
```

### Frontend Error Display
```python
ErrorResponse(
    error_type="RPCConnectionError",
    message="Failed to connect to Flare RPC",
    details={"endpoint": "https://coston2-api.flare.network"},
    timestamp=datetime.now()
)
```

## 📦 Entry Point Configuration

### Main Entry Point
```python
# src/flare_guardian/__main__.py
"""
Main entry point for FlareGuardian.
Usage: python -m flare_guardian [command]
"""

import sys
from flare_guardian.cli import main

if __name__ == "__main__":
    sys.exit(main())
```

### PYTHONPATH Setup
```bash
# .env file
export PYTHONPATH="${PWD}/src"

# Or pyproject.toml
[tool.setuptools]
package-dir = {"": "src"}
```

## 🚀 Deployment Checklist

- [x] Schema system with Pydantic models
- [x] Base agent abstract class
- [x] FTSO Agent with system prompt & tools
- [ ] FDC Agent implementation
- [ ] Refactor Analyst Agent with prompt
- [ ] Refactor Guardrail Agent with prompt
- [ ] Refactor Executor Agent with prompt
- [ ] FastAPI application setup
- [ ] WebSocket streaming implementation
- [ ] REST API endpoints
- [ ] Error handling middleware
- [ ] Entry point configuration
- [ ] Docker deployment config
- [ ] Frontend integration docs

## 📚 Next Steps

1. **Create FastAPI Backend** (`api/app.py`)
   - WebSocket streaming for real-time events
   - REST endpoints for FTSO/FDC/Guardian
   - Error handling middleware

2. **Implement FDC Agent** (`agents/fdc_agent.py`)
   - Merkle proof verification
   - Cross-chain attestation parsing
   - Source data validation

3. **Refactor Existing Agents**
   - Move Analyst to use BaseAgent
   - Add system prompts to all agents
   - Standardize tool definitions

4. **Entry Point & CLI**
   - Create `__main__.py`
   - Add CLI commands (run, simulate, monitor)
   - Fix all absolute imports

5. **Testing & Documentation**
   - Unit tests for each agent
   - Integration tests for API
   - OpenAPI schema generation
   - Frontend integration guide

## 🎯 Success Metrics

- ✅ **Modularity**: Each agent independently testable
- ✅ **Type Safety**: All data validated with Pydantic
- 🔄 **API Ready**: FastAPI with OpenAPI docs
- 🔄 **Real-time**: WebSocket streaming functional
- 🔄 **Production**: Error handling, logging, monitoring
- 🔄 **Documented**: Clear system prompts & tool definitions
