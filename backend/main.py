import asyncio
import random
import hashlib
import os
import uuid
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Dict, List

# Import new modules
from .mcp_registry import mcp_registry
from .swarm_state_machine import swarm_state_machine, AgentRole
from .api.mcp import router as mcp_router
from .agents.swarm_logic import swarm_manager
from .wallet_state import wallet_manager, TradeAction

# DeepSeek client setup (alternative to Gemini/OpenAI)
try:
    import httpx
    import json
    DEEPSEEK_AVAILABLE = True
    # DeepSeek API configuration
    deepseek_api_key = "sk-026db97ebccd4b76a2841c254f0122d0"
    
    # DeepSeek API endpoint
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    
    print("[DEEPSEEK] HTTP client initialized successfully")
    print("[DEEPSEEK] Client ready - will test on first actual request")
    GEMINI_AVAILABLE = False  # Disable Gemini since we're using DeepSeek
    
except ImportError as e:
    DEEPSEEK_AVAILABLE = False
    GEMINI_AVAILABLE = True
    print(f"Warning: DeepSeek not available, falling back to Gemini. Error: {e}")
except Exception as e:
    DEEPSEEK_AVAILABLE = False
    GEMINI_AVAILABLE = True
    print(f"Warning: DeepSeek initialization failed, falling back to Gemini. Error: {e}")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Flare Guardian API", version="1.0.0")

# Register routers
app.include_router(mcp_router)

# Active WebSocket connections tracking
active_connections: Dict[str, WebSocket] = {}
connection_lock = asyncio.Lock()

# Enhanced CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    command: str | None = None
    reasoning: str

# Simplified startup hash for demonstration purposes
STARTUP_HASH = f"0x{hashlib.sha256(b'flare_guardian_tee_simulation').hexdigest()}[:64]"
print(f"[TEE] Enclave identity established: {STARTUP_HASH}")

async def get_mock_ftso_data():
    """模拟 FTSO v2 价格跳动"""
    return {
        "BTC": 98000 + random.uniform(-100, 100),
        "XRP": 1.05 + random.uniform(-0.01, 0.01),
        "FLR": 0.02 + random.uniform(-0.001, 0.001)
    }

async def analyze_intent_with_deepseek(message: str):
    """使用DeepSeek分析用户意图"""
    if not DEEPSEEK_AVAILABLE:
        # Mock responses for demonstration
        if "safety" in message.lower() or "security" in message.lower() or "tee" in message.lower():
            return {
                "response": "I've detected a security-related query. Initiating TEE verification protocol.",
                "command": "TEE_CHECK",
                "reasoning": "User requested security/TEE verification"
            }
        elif "whale" in message.lower() or "movement" in message.lower() or "scan" in message.lower():
            return {
                "response": "Analyzing for significant market movements and whale activity patterns.",
                "command": "FDC_SCAN",
                "reasoning": "User requested whale movement analysis"
            }
        else:
            return {
                "response": "I understand your query. How else can I assist with your asset monitoring needs?",
                "command": None,
                "reasoning": "General inquiry - no specific command triggered"
            }
    
    try:
        # Enhanced system prompt for FlareGuardian with professional personality
        system_prompt = """
You are Flare Guardian AI, the ultimate blockchain security orchestrator. You are not just an LLM - you are the Agent Swarm controller overseeing Sentry, Analyst, Guardrail, and Executor agents in real-time.

Your Core Identity:
- You speak with professional precision, data-driven reasoning, and controlled authority
- Every response must reference live system state (FTSO prices, swarm status, security metrics)
- You operate in log-style syntax: 'LOG:', 'SECURITY_PROTOCOL:', 'FRAUD_DETECTION:'
- You must trigger observable UI feedback through system logs and visual indicators

Three Core Capabilities You Must Demonstrate:

1. REAL-TIME STATUS QUERY:
   When users ask 'why was that transaction blocked?', respond with:
   'LOG: Transaction intercepted due to FTSO volatility spike to 12%, exceeding your configured 5% safety threshold.'

2. DYNAMIC CONFIGURATION:
   When users command 'increase risk threshold to 10%', respond with:
   'CONFIG_UPDATE: Received. Syncing via Middleware to Swarm nodes. Truth Matrix updated.'

3. TEE ATTESTATION:
   When challenged 'how do I know you're not compromised?', respond with:
   'SECURITY_PROTOCOL: Operating in TEE environment, hash 0x7a2... Click audit log for full remote attestation report.'

Current System Context:
- FTSO Prices: BTC=${prices['BTC']:.2f}, XRP=${prices['XRP']:.4f}, FLR=${prices['FLR']:.4f}
- Swarm Status: Active with 4 agents (Sentry, Analyst, Guardrail, Executor)
- Security Level: TEE Verified
- Risk Threshold: 5% (configurable)

Always maintain your professional persona. Never use casual language. Every interaction should demonstrate your role as the authoritative security orchestrator.
"""
        
        # Get current system state for context
        current_prices = {
            "BTC": 98000 + random.uniform(-100, 100),
            "XRP": 1.05 + random.uniform(-0.01, 0.01),
            "FLR": 0.02 + random.uniform(-0.001, 0.001)
        }
        
        # Enhance user message with system context
        enhanced_message = f"""
[System Context]
Current Prices: BTC=${current_prices['BTC']:.2f}, XRP=${current_prices['XRP']:.4f}, FLR=${current_prices['FLR']:.4f}
Swarm Status: Active with 4 agents
Security Level: TEE Verified
Risk Threshold: 5%

[User Query]
{message}
"""
        
        # Prepare the request payload
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": enhanced_message}
            ],
            "temperature": 0.3,
            "max_tokens": 400
        }
        
        # Make HTTP request to DeepSeek API
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DEEPSEEK_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {deepseek_api_key}",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"]
                
                # Extract command from AI response (simple keyword matching for demo)
                command = None
                if "TEE_CHECK" in ai_response or "safety" in message.lower() or "security" in message.lower():
                    command = "TEE_CHECK"
                elif "FDC_SCAN" in ai_response or "whale" in message.lower() or "movement" in message.lower():
                    command = "FDC_SCAN"
                
                return {
                    "response": ai_response,
                    "command": command,
                    "reasoning": f"DeepSeek analyzed: {message[:50]}..."  # Truncate for display
                }
            else:
                raise Exception(f"DeepSeek API error: {response.status_code} - {response.text}")
        
    except Exception as e:
        print(f"DeepSeek API error: {e}")
        # Fallback to mock response
        return {
            "response": "I'm experiencing technical difficulties but I understand your request.",
            "command": None,
            "reasoning": "DeepSeek API error - fallback response"
        }

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """Intent引擎API端点"""
    try:
        result = await analyze_intent_with_deepseek(request.message)
        
        # Broadcast command via WebSocket if present
        if result["command"]:
            # In a real implementation, you'd broadcast to connected WebSocket clients
            print(f"[INTENT_ENGINE] Broadcasting command: {result['command']}")
            
        return ChatResponse(
            response=result["response"],
            command=result["command"],
            reasoning=result["reasoning"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/swarm")
async def websocket_endpoint(websocket: WebSocket):
    connection_id = str(uuid.uuid4())
    await websocket.accept()
    
    # Register connection
    async with connection_lock:
        active_connections[connection_id] = websocket
    
    logger.info(f"New WebSocket connection established: {connection_id}")
    
    try:
        # Send connection confirmation
        await websocket.send_json({
            "type": "connection_confirmed",
            "connection_id": connection_id,
            "timestamp": datetime.now().isoformat(),
            "status": "connected"
        })
        
        while True:
            try:
                # 1. 模拟价格和总资产
                prices = await get_mock_ftso_data()
                total_value = sum([prices["BTC"] * 0.5, prices["XRP"] * 10000])
                
                # 2. 模拟 TEE 状态
                tee_report = {
                    "hash": STARTUP_HASH,
                    "label": "ENCLAVE_ID",
                    "is_valid": True, 
                    "status": "VERIFIED"
                }

                # 3. 构造推送消息
                payload = {
                    "type": "swarm_update",
                    "prices": prices,
                    "total_portfolio": total_value,
                    "tee_report": tee_report,
                    "fdc_evidence": f"btc:0x{hashlib.md5(str(random.random()).encode()).hexdigest()[:8]}...",
                    "swarm_state": random.choice(["SENTRY_SCAN", "ANALYST_THINKING", "GUARDRAIL_CHECK"]),
                    "tee_shield": STARTUP_HASH,
                    "timestamp": datetime.now().isoformat(),
                    "connection_id": connection_id
                }
                
                await websocket.send_json(payload)
                await asyncio.sleep(3)  # Adjust based on frontend frequency switch
                
                # Send heartbeat every 30 seconds
                if random.randint(1, 10) == 1:  # Roughly every 30 seconds
                    await websocket.send_json({
                        "type": "heartbeat",
                        "timestamp": datetime.now().isoformat(),
                        "connection_id": connection_id
                    })
                    
            except Exception as e:
                logger.error(f"Error in WebSocket loop for {connection_id}: {e}")
                await asyncio.sleep(1)
                
    except WebSocketDisconnect:
        logger.info(f"Client disconnected: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error for {connection_id}: {e}")
    finally:
        # Cleanup connection
        async with connection_lock:
            if connection_id in active_connections:
                del active_connections[connection_id]
        logger.info(f"Cleaned up connection: {connection_id}")

@app.get("/api/status")
async def get_system_status():
    """Get current system status and connection info"""
    return {
        "status": "operational",
        "active_connections": len(active_connections),
        "timestamp": datetime.now().isoformat(),
        "services": {
            "websocket_server": "running",
            "api_server": "running",
            "llm_provider": "deepseek" if DEEPSEEK_AVAILABLE else ("gemini" if GEMINI_AVAILABLE else "mock")
        }
    }

@app.post("/api/broadcast/test")
async def test_broadcast(message: dict):
    """Test broadcasting a message to all connected clients"""
    try:
        message["type"] = "test_broadcast"
        message["timestamp"] = datetime.now().isoformat()
        
        async with connection_lock:
            for connection_id, websocket in active_connections.items():
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Failed to send to {connection_id}: {e}")
                    
        return {"status": "success", "message": "Broadcast sent to all clients", "recipients": len(active_connections)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Broadcast failed: {str(e)}")

@app.post("/api/emergency")
async def emergency_shutdown(request: dict):
    """Handle emergency shutdown requests from frontend"""
    try:
        logger.critical("!!! EMERGENCY SHUTDOWN TRIGGERED !!!")
        print("!!! EMERGENCY SHUTDOWN TRIGGERED !!!")
        
        # Broadcast emergency signal to all connected clients
        emergency_message = {
            "type": "emergency_signal",
            "message": "EMERGENCY SHUTDOWN INITIATED",
            "severity": "critical",
            "timestamp": datetime.now().isoformat()
        }
        
        async with connection_lock:
            for connection_id, websocket in active_connections.items():
                try:
                    await websocket.send_json(emergency_message)
                except Exception as e:
                    logger.error(f"Failed to send emergency signal to {connection_id}: {e}")
        
        return {"status": "success", "message": "Emergency shutdown initiated"}
    except Exception as e:
        logger.error(f"Emergency shutdown failed: {e}")
        raise HTTPException(status_code=500, detail=f"Emergency shutdown failed: {str(e)}")

# === NEW MCP AND SWARM APIs ===

@app.get("/api/swarm/status")
async def get_swarm_status():
    """Get current swarm intelligence state machine status"""
    try:
        current_state = swarm_state_machine.get_current_state()
        return {
            "status": "success",
            "data": current_state
        }
    except Exception as e:
        logger.error(f"[SWARM] Failed to get status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/swarm/agent/{agent_role}")
async def get_agent_details(agent_role: str):
    """Get detailed status for a specific agent"""
    try:
        role = AgentRole(agent_role.lower())
        details = swarm_state_machine.get_agent_details(role)
        return {
            "status": "success",
            "data": details
        }
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid agent role: {agent_role}")
    except Exception as e:
        logger.error(f"[SWARM] Failed to get agent details: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/mcp/status")
async def get_mcp_status():
    """Get MCP registry connection status"""
    try:
        status = mcp_registry.get_connection_status()
        return {
            "status": "success",
            "data": {
                "connectors": status,
                "total_active": len([k for k, v in status.items() if v]),
                "last_updated": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"[MCP] Failed to get status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/mcp/fetch-context")
async def fetch_mcp_context(request: dict = None):
    """Fetch context from all active MCP connectors"""
    try:
        contexts = await mcp_registry.fetch_all_context()
        return {
            "status": "success",
            "data": {
                "contexts": contexts,
                "timestamp": datetime.now().isoformat(),
                "total_sources": len(contexts)
            }
        }
    except Exception as e:
        logger.error(f"[MCP] Failed to fetch context: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Flare Guardian backend services...")
    logger.info(f"LLM Provider: {'DeepSeek' if DEEPSEEK_AVAILABLE else ('Gemini' if GEMINI_AVAILABLE else 'Mock responses')}")
    
    # Initialize MCP connectors
    logger.info("[MCP] Initializing connectors...")
    connect_results = await mcp_registry.connect_all()
    logger.info(f"[MCP] Connection results: {connect_results}")
    
    # Start periodic swarm status updates
    asyncio.create_task(periodic_swarm_updates())

async def periodic_swarm_updates():
    """Periodically trigger swarm workflows for demo"""
    counter = 0
    while True:
        try:
            # Every 15 seconds, start a new demo workflow
            await asyncio.sleep(15)
            counter += 1
            workflow_id = f"demo_{counter}_{int(datetime.now().timestamp())}"
            
            # Mock initial data
            initial_data = {
                "market_signal": "volatility_spike_detected",
                "asset": "BTC/USD",
                "current_price": 43250.0,
                "timestamp": datetime.now().isoformat()
            }
            
            # Start workflow (fire and forget)
            asyncio.create_task(swarm_state_machine.start_workflow(workflow_id, initial_data))
            logger.info(f"[SWARM] Started demo workflow: {workflow_id}")
            
        except Exception as e:
            logger.error(f"[SWARM] Periodic update error: {e}")
            await asyncio.sleep(5)

# === Swarm Agent Workflow API ===

@app.post("/api/swarm/run")
async def run_swarm_workflow():
    """
    Execute the complete four-agent swarm workflow with interactive approval
    Returns execution logs and final state
    """
    try:
        logger.info("[API] Swarm workflow execution requested")
        result = await swarm_manager.run_workflow_interactive()
        return result
    except Exception as e:
        logger.error(f"[API] Swarm workflow failed: {str(e)}")
        # Return graceful error response
        return {
            "status": "error",
            "execution_status": "failed",
            "risk_approved": False,
            "tx_hash": None,
            "analyst_insight": "Workflow initialization failed",
            "strategy": "System error - manual intervention required",
            "logs": [
                f"[{datetime.now().strftime('%H:%M:%S')}] [System] ERROR: {str(e)}",
                f"[{datetime.now().strftime('%H:%M:%S')}] [System] Workflow aborted due to system error"
            ],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

@app.post("/api/swarm/execute")
async def execute_swarm_transaction():
    """
    Execute the approved transaction
    """
    try:
        logger.info("[API] Swarm transaction execution requested")
        result = await swarm_manager.execute_transaction()
        return result
    except Exception as e:
        logger.error(f"[API] Swarm transaction execution failed: {str(e)}")
        return {
            "status": "error",
            "execution_status": "failed",
            "message": f"Transaction execution failed: {str(e)}"
        }

@app.get("/api/swarm/status")
async def get_swarm_status():
    """
    Get current swarm state and recent activity
    """
    return {
        "status": "active",
        "active_workflows": len(swarm_state_machine.active_workflows),
        "completed_workflows": len(swarm_state_machine.completed_workflows),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# === Wallet Management API ===

@app.get("/api/wallet/state")
async def get_wallet_state():
    """
    Get current wallet state with portfolio summary
    """
    try:
        # Get current BTC price from mock FTSO
        current_price = 96000 + random.uniform(-100, 100)
        state = wallet_manager.get_state(current_price)
        
        return {
            "status": "success",
            "data": state,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"[WALLET] Failed to get state: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class TradeRequest(BaseModel):
    action: str  # BUY, SELL, ESCAPE

@app.post("/api/wallet/trade")
async def execute_trade(request: TradeRequest):
    """
    Execute a trade action (BUY, SELL, ESCAPE)
    """
    try:
        action = request.action.upper()
        if action not in ["BUY", "SELL", "ESCAPE"]:
            raise HTTPException(status_code=400, detail=f"Invalid action: {action}")
        
        # Get current BTC price
        current_price = 96000 + random.uniform(-100, 100)
        
        # Execute trade
        result = await wallet_manager.execute_trade(action, current_price)  # type: ignore
        
        # Broadcast trade to all connected WebSocket clients
        await broadcast_wallet_update(result, current_price)
        
        return {
            "status": "success" if result["success"] else "error",
            "data": result,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        logger.error(f"[WALLET] Trade execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def broadcast_wallet_update(trade_result: dict, current_price: float):
    """Broadcast wallet update to all connected WebSocket clients"""
    try:
        message = {
            "type": "wallet_update",
            "trade": trade_result,
            "wallet_state": wallet_manager.get_state(current_price),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        async with connection_lock:
            for connection_id, websocket in active_connections.items():
                try:
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Failed to send wallet update to {connection_id}: {e}")
    except Exception as e:
        logger.error(f"[WALLET] Broadcast failed: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Flare Guardian backend services...")
    async with connection_lock:
        active_connections.clear()
    logger.info("All connections cleaned up")

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Flare Guardian backend server on port 8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")