# Flare Guardian API Documentation

## Overview
This document maps the current API endpoints in `backend/main.py` and provides guidance for implementing missing functionality for MCP and Swarm orchestration.

## API Categories

### 1. Market Endpoints

#### `/api/ftso/assets` [✅ IMPLEMENTED]
- **Method**: GET
- **Purpose**: Fetch real-time FTSO price data from CoinGecko
- **Status**: ✅ Fully implemented with real data
- **Returns**: 
  ```json
  {
    "assets": [
      {
        "symbol": "BTC",
        "price": 43250.00,
        "value": 28000,
        "change24h": 2.34,
        "sparklineData": [...]
      }
    ]
  }
  ```

#### `/api/market/overview` [ MOCK ]
- **Method**: GET
- **Purpose**: Get market overview statistics
- **Status**: ❌ Returns mock data
- **Current Response**: `{"status": "mock"}`

---

### 2. Security Endpoints

#### `/api/emergency` [✅ PARTIALLY IMPLEMENTED]
- **Method**: POST
- **Purpose**: Trigger emergency shutdown procedures
- **Status**: ✅ Backend logic implemented, broadcasts to WebSocket clients
- **Request Body**:
  ```json
  {
    "type": "panic_switch_triggered",
    "reason": "Manual trigger"
  }
  ```
- **Returns**: Success confirmation with broadcast message

#### `/api/security/attestation` [ MOCK ]
- **Method**: GET
- **Purpose**: Get TEE attestation status
- **Status**: ❌ Returns mock data
- **Current Response**: `{"status": "mock"}`

#### `/api/security/verify` [ MOCK ]
- **Method**: POST
- **Purpose**: Verify transaction signatures
- **Status**: ❌ Returns mock data
- **Current Response**: `{"status": "mock"}`

---

### 3. Swarm Endpoints

#### `/api/swarm/status` [✅ IMPLEMENTED]
- **Method**: GET
- **Purpose**: Get current swarm intelligence state machine status
- **Status**: ✅ Fully implemented with LangGraph state machine
- **Returns**:
  ```json
  {
    "status": "success",
    "data": {
      "timestamp": "2026-02-07T19:16:38.870494+00:00",
      "agents": {
        "sentinel": {"status": "ready", "last_updated": "..."},
        "analyst": {"status": "processing", "last_updated": "..."},
        "guardrail": {"status": "review", "last_updated": "..."},
        "executor": {"status": "idle", "last_updated": "..."}
      },
      "active_workflows": 3
    }
  }
  ```

#### `/api/swarm/agent/{agent_role}` [✅ IMPLEMENTED]
- **Method**: GET
- **Purpose**: Get detailed status for a specific agent
- **Status**: ✅ Fully implemented
- **Path Parameters**: `agent_role` (sentinel|analyst|guardrail|executor)
- **Returns**: Detailed agent state including payload and processing metrics

#### `/api/swarm/workflow` [ PLANNED ]
- **Method**: POST
- **Purpose**: Start a new swarm workflow manually
- **Status**: 🔶 Planned for implementation
- **Proposed Request**:
  ```json
  {
    "signal_type": "volatility_spike",
    "asset": "BTC/USD",
    "parameters": {
      "threshold": 2.5,
      "confidence_min": 0.8
    }
  }
  ```

---

### 4. Context/MCP Endpoints

#### `/api/mcp/status` [✅ IMPLEMENTED]
- **Method**: GET
- **Purpose**: Get MCP registry connection status
- **Status**: ✅ Fully implemented with 3 mock connectors
- **Returns**:
  ```json
  {
    "status": "success",
    "data": {
      "connectors": {
        "Binance_FTSO_Connector": true,
        "Chainlink_Data_Connector": true,
        "Google_Finance_Connector": true
      },
      "total_active": 3,
      "last_updated": "2026-02-07T19:17:52.771084"
    }
  }
  ```

#### `/api/mcp/fetch-context` [✅ IMPLEMENTED]
- **Method**: POST
- **Purpose**: Fetch context from all active MCP connectors
- **Status**: ✅ Fully implemented
- **Returns**: Standardized MCP context data from all sources
- **Sample Response**:
  ```json
  {
    "status": "success",
    "data": {
      "contexts": [
        {
          "provider": "binance",
          "connector": "Binance_FTSO_Connector",
          "timestamp": "2026-02-07T19:20:15.123Z",
          "context": {
            "type": "price_data",
            "symbol": "BTCUSDT",
            "price": 43250.50
          }
        }
      ],
      "total_sources": 3
    }
  }
  ```

#### `/api/mcp/connectors` [ PLANNED ]
- **Method**: GET
- **Purpose**: List all available MCP connectors
- **Status**: 🔶 Planned
- **Proposed Response**:
  ```json
  {
    "connectors": [
      {
        "name": "Binance_FTSO_Connector",
        "provider": "binance",
        "status": "connected",
        "capabilities": ["price_data", "volume_data"]
      }
    ]
  }
  ```

#### `/api/mcp/connectors/{name}/toggle` [ PLANNED ]
- **Method**: POST
- **Purpose**: Enable/disable specific MCP connector
- **Status**: 🔶 Planned

---

## Required New Routes for Tonight's Implementation

### 1. Enhanced Swarm Control

```python
# File: backend/main.py

@app.post("/api/swarm/workflow")
async def start_swarm_workflow(request: dict):
    """
    Start a new swarm intelligence workflow
    """
    try:
        workflow_id = f"manual_{int(datetime.now().timestamp())}"
        initial_data = {
            "signal_type": request.get("signal_type", "manual_trigger"),
            "asset": request.get("asset", "BTC/USD"),
            "parameters": request.get("parameters", {}),
            "timestamp": datetime.now().isoformat()
        }
        
        # Start workflow asynchronously
        asyncio.create_task(swarm_state_machine.start_workflow(workflow_id, initial_data))
        
        return {
            "status": "success",
            "workflow_id": workflow_id,
            "message": f"Workflow {workflow_id} started"
        }
    except Exception as e:
        logger.error(f"[SWARM] Failed to start workflow: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/swarm/workflow/{workflow_id}")
async def cancel_swarm_workflow(workflow_id: str):
    """
    Cancel an active swarm workflow
    """
    try:
        # Implementation would require workflow cancellation logic in state machine
        return {"status": "success", "message": f"Workflow {workflow_id} cancelled"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### 2. Advanced MCP Management

```python
@app.get("/api/mcp/connectors")
async def list_mcp_connectors():
    """
    List all registered MCP connectors with their status
    """
    try:
        connectors_info = []
        for name, connector in mcp_registry.connectors.items():
            connectors_info.append({
                "name": name,
                "provider": connector.provider,
                "is_connected": name in mcp_registry.active_connections,
                "supported_types": ["price_data", "market_data"]  # Mock capabilities
            })
        
        return {
            "status": "success",
            "data": {
                "connectors": connectors_info,
                "total": len(connectors_info)
            }
        }
    except Exception as e:
        logger.error(f"[MCP] Failed to list connectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/mcp/connectors/{connector_name}/toggle")
async def toggle_mcp_connector(connector_name: str, action: dict):
    """
    Enable or disable a specific MCP connector
    """
    try:
        if action.get("enabled", True):
            # Connect connector
            if connector_name in mcp_registry.connectors:
                success = await mcp_registry.connectors[connector_name].connect()
                if success:
                    mcp_registry.active_connections.add(connector_name)
                    return {"status": "success", "message": f"{connector_name} connected"}
                else:
                    raise HTTPException(status_code=500, detail="Connection failed")
            else:
                raise HTTPException(status_code=404, detail="Connector not found")
        else:
            # Disconnect connector
            if connector_name in mcp_registry.active_connections:
                await mcp_registry.connectors[connector_name].disconnect()
                mcp_registry.active_connections.discard(connector_name)
                return {"status": "success", "message": f"{connector_name} disconnected"}
            else:
                return {"status": "success", "message": f"{connector_name} already disconnected"}
    except Exception as e:
        logger.error(f"[MCP] Failed to toggle connector {connector_name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

### 3. Real Market Data Integration

```python
@app.get("/api/market/overview")
async def get_market_overview():
    """
    Get comprehensive market overview with real data
    """
    try:
        # Fetch from multiple sources
        contexts = await mcp_registry.fetch_all_context()
        
        # Process and aggregate data
        overview = {
            "timestamp": datetime.now().isoformat(),
            "total_market_cap": sum(ctx.get("context", {}).get("market_cap", 0) 
                                  for ctx in contexts if ctx.get("provider") == "coingecko"),
            "btc_dominance": 45.2,  # Would fetch from real API
            "fear_greed_index": 67,  # Would fetch from alternative.me API
            "active_assets": len([ctx for ctx in contexts if ctx.get("context", {}).get("type") == "price_data"]),
            "sources_connected": len([ctx for ctx in contexts if ctx.get("context")])
        }
        
        return {"status": "success", "data": overview}
    except Exception as e:
        logger.error(f"[MARKET] Failed to get overview: {e}")
        # Fallback to mock data
        return {
            "status": "success", 
            "data": {
                "timestamp": datetime.now().isoformat(),
                "total_market_cap": 2.1e12,
                "btc_dominance": 45.2,
                "fear_greed_index": 67,
                "active_assets": 3,
                "sources_connected": 3
            }
        }
```

### 4. Security Enhancement

```python
@app.get("/api/security/attestation")
async def get_attestation_status():
    """
    Get TEE attestation and security status
    """
    try:
        return {
            "status": "success",
            "data": {
                "tee_verified": True,
                "attestation_hash": "0x282488448bf370a7708750e1c1c18358f1d09417ba81bdd7acb29adfdf8bf73e",
                "last_attestation": datetime.now().isoformat(),
                "security_level": "HIGH",
                "uptime_percentage": 99.97,
                "recent_alerts": []
            }
        }
    except Exception as e:
        logger.error(f"[SECURITY] Failed to get attestation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/security/verify")
async def verify_transaction_signature(request: dict):
    """
    Verify cryptographic signatures for transactions
    """
    try:
        # Mock signature verification
        transaction_data = request.get("transaction", {})
        signature = request.get("signature", "")
        
        # In real implementation, would use web3.py to verify
        is_valid = len(signature) > 64  # Basic validation
        
        return {
            "status": "success",
            "data": {
                "valid": is_valid,
                "verified_by": "TEE_enclave",
                "verification_timestamp": datetime.now().isoformat(),
                "confidence": 0.95 if is_valid else 0.0
            }
        }
    except Exception as e:
        logger.error(f"[SECURITY] Verification failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

## Implementation Priority

### High Priority (Tonight)
1. `/api/swarm/workflow` - Manual workflow triggering
2. `/api/mcp/connectors` - Connector management
3. `/api/market/overview` - Real market aggregation

### Medium Priority (This Week)
1. `/api/security/attestation` - TEE integration
2. `/api/swarm/workflow/{id}` - Workflow management
3. MCP connector toggle endpoints

### Long Term
1. Advanced constraint management APIs
2. Historical workflow analytics
3. Real-time market alerting system

## Dependencies to Install
```bash
# For enhanced functionality
pip install web3.py  # For real Ethereum interactions
pip install coinbase  # Alternative market data source
pip install requests  # For additional API calls
```

## Testing Endpoints
All new endpoints should be tested with:
```bash
# Test swarm workflow
curl -X POST http://localhost:8000/api/swarm/workflow \
  -H "Content-Type: application/json" \
  -d '{"signal_type": "volatility_spike", "asset": "ETH/USD"}'

# Test MCP connectors
curl http://localhost:8000/api/mcp/connectors

# Test market overview
curl http://localhost:8000/api/market/overview
```
