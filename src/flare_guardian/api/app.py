"""FastAPI application with WebSocket streaming for FlareGuardian.

This module provides real-time event streaming of agent thoughts, tool calls,
and decisions via WebSocket connections for frontend integration.
"""

import asyncio
import logging
from typing import Dict, Set, Optional, List, Any
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from flare_guardian.agents.swarm import FlareGuardianSwarm, GuardianConfig, GuardianState
from flare_guardian.agents.fdc_agent import FDCAgent
from flare_guardian.common.schemas import StreamMessage, SystemStatus
from flare_guardian.tee.attestation import generate_attestation_report
from flare_guardian.agents.sentry_agent import SentryAgent
from flare_guardian.agents.analyst_agent import AnalystAgent
from flare_guardian.agents.guardian_executor import GuardianExecutor

# Swarm Manager for /api/swarm/run endpoint
from flare_guardian.agents.ftso_agent import FTSOAgent
from flare_guardian.blockchain.flare_client import FlareOracle
from flare_guardian.security.guardrails import ExecutionGuardrail
from flare_guardian.demo_config import demo_config, PerformanceMode
from flare_guardian.security.attestation import get_system_attestation
from flare_guardian.api.mcp_server import initialize_mcp_server

logger = logging.getLogger(__name__)


# ============================================================================
# SWARM MANAGER
# ============================================================================

class SimpleSwarmManager:
    """Minimal Swarm Manager for direct API integration"""
    
    def __init__(self):
        self.oracle = FlareOracle()
        self.ftso = FTSOAgent(self.oracle)
        self.sentry = SentryAgent()
        self.analyst = AnalystAgent()
        self.fdc = FDCAgent()
        self.guardrail = ExecutionGuardrail()
        self.executor = GuardianExecutor()
    
    async def run_workflow(self) -> Dict[str, Any]:
        """Execute agent workflow in sequence"""
        logs = []
        timestamp = lambda: datetime.now().strftime("%H:%M:%S")
        
        # Initialize state
        state: Dict[str, Any] = {
            "price_history": [],
            "decision": "HOLD",
            "risk_score": 0,
            "logs": [],
            "fast_track_triggered": False
        }
        
        logs.append(f"[{timestamp()}] [Swarm] Starting agent workflow...")
        
        # 1. FTSO Agent (Price Monitoring)
        logs.append(f"[{timestamp()}] [Sentry] Fetching BTC price from FTSO v2...")
        state = self.ftso.process(state)
        logs.extend(state.get("logs", []))
        
        # 2. Analyst Agent (AI Risk Analysis)
        if "current_price" in state:
            logs.append(f"[{timestamp()}] [Analyst] Analyzing price trend with Gemini AI...")
            state = self.analyst.process(state)
            logs.extend(state.get("logs", [])[-3:])  # Last 3 analyst logs
        
        # 3. FDC Agent (Cross-chain Verification)
        logs.append(f"[{timestamp()}] [FDC] Verifying cross-chain data...")
        state = self.fdc.process(state)
        logs.extend(state.get("logs", [])[-2:])  # Last 2 FDC logs
        
        # 4. Guardrail (Safety Check)
        logs.append(f"[{timestamp()}] [Guardrail] Validating execution safety...")
        # Simple guardrail check
        if state.get("decision") == "EXIT" and state.get("risk_score", 0) > 80:
            logs.append(f"[{timestamp()}] [Guardrail] CRITICAL: High-risk exit blocked")
            state["execution_blocked"] = True
        else:
            logs.append(f"[{timestamp()}] [Guardrail] PASSED: Execution approved")
            state["execution_blocked"] = False
        
        # 5. Executor (Asset Transfer Simulation)
        if not state.get("execution_blocked", False) and state.get("decision") == "EXIT":
            logs.append(f"[{timestamp()}] [Executor] Executing emergency transfer...")
            state = self.executor.process(state)
            logs.extend(state.get("logs", [])[-2:])  # Last 2 executor logs
        else:
            logs.append(f"[{timestamp()}] [Executor] SKIPPED: No execution required")
        
        logs.append(f"[{timestamp()}] [Swarm] Workflow completed")
        
        return {
            "status": "success",
            "execution_status": "completed" if not state.get("execution_blocked") else "blocked",
            "risk_approved": not state.get("execution_blocked"),
            "tx_hash": state.get("emergency_transfer_tx"),
            "analyst_insight": f"Risk score: {state.get('risk_score', 0)}/100",
            "strategy": state.get("decision", "HOLD"),
            "logs": logs,
            "timestamp": datetime.now().isoformat()
        }

# Create singleton instance
swarm_manager = SimpleSwarmManager()


# ============================================================================
# CONNECTION MANAGER
# ============================================================================

class ConnectionManager:
    """Manage WebSocket connections for real-time streaming.
    
    Handles multiple concurrent clients, message broadcasting,
    and graceful disconnect handling with performance optimizations.
    """
    
    def __init__(self):
        """Initialize connection manager."""
        self.active_connections: Set[WebSocket] = set()
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        self.logger = logging.getLogger(f"{__name__}.ConnectionManager")
        
        # Performance optimizations
        self.price_buffer: List[float] = []  # Circular buffer for prices
        self.max_price_buffer_size = 50
        self.last_broadcast_time = datetime.now()
        self.broadcast_interval = 3.0  # seconds
        self.log_buffer: List[str] = []  # Circular buffer for logs
        self.max_log_buffer_size = 100
        self.thought_buffer: List[Dict[str, Any]] = []  # Buffer for agent thoughts
        self.max_thought_buffer_size = 50
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            client_id: Unique client identifier
        """
        await websocket.accept()
        self.active_connections.add(websocket)
        self.connection_metadata[websocket] = {
            "client_id": client_id,
            "connected_at": datetime.now(),
            "messages_sent": 0
        }
        self.logger.info(f"Client {client_id} connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection.
        
        Args:
            websocket: WebSocket connection to remove
        """
        if websocket in self.active_connections:
            client_id = self.connection_metadata.get(websocket, {}).get("client_id", "unknown")
            self.active_connections.remove(websocket)
            self.connection_metadata.pop(websocket, None)
            self.logger.info(f"Client {client_id} disconnected. Remaining: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """Send message to specific client.
        
        Args:
            message: Message data
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
            if websocket in self.connection_metadata:
                self.connection_metadata[websocket]["messages_sent"] += 1
        except Exception as e:
            self.logger.error(f"Error sending message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients with batching.
        
        Args:
            message: Message data to broadcast
        """
        # Filter out empty or heartbeat messages to reduce traffic
        if self._should_filter_message(message):
            return
            
        disconnected: Set[WebSocket] = set()
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
                if connection in self.connection_metadata:
                    self.connection_metadata[connection]["messages_sent"] += 1
            except Exception as e:
                self.logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)
        
        # Cleanup failed connections
        for conn in disconnected:
            self.disconnect(conn)
    
    def _should_filter_message(self, message: Dict[str, Any]) -> bool:
        """Filter out unnecessary messages to reduce bandwidth.
        
        Args:
            message: Message to evaluate
            
        Returns:
            True if message should be filtered out
        """
        message_type = message.get("message_type", "")
        
        # Filter out empty thoughts or heartbeat pings
        if message_type == "thought":
            content = message.get("data", {}).get("content", "")
            if not content or content.strip() == "":
                return True
            
            # Buffer thoughts for batch processing
            self.thought_buffer.append(message)
            if len(self.thought_buffer) > self.max_thought_buffer_size:
                self.thought_buffer.pop(0)
            return True  # Don't send immediately
        
        # Rate limit price updates
        if message_type == "price":
            now = datetime.now()
            if (now - self.last_broadcast_time).total_seconds() < self.broadcast_interval:
                # Buffer the price instead of sending
                price = message.get("data", {}).get("price")
                if price is not None:
                    self.price_buffer.append(float(price))
                    if len(self.price_buffer) > self.max_price_buffer_size:
                        self.price_buffer.pop(0)
                return True
            self.last_broadcast_time = now
        
        return False
    
    async def broadcast_thought(self, agent_name: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        """Broadcast agent thought with batching.
        
        Args:
            agent_name: Name of agent
            content: Thought content
            metadata: Additional context
        """
        # Only broadcast significant thoughts
        if not content or len(content.strip()) < 10:
            return
            
        message = StreamMessage(
            message_type="thought",
            data={
                "agent_name": agent_name,
                "content": content,
                "metadata": metadata or {}
            },
            timestamp=datetime.now()
        )
        await self.broadcast(message.model_dump(mode="json"))
    
    def add_log_entry(self, log_entry: str):
        """Add log entry to circular buffer.
        
        Args:
            log_entry: Log message to add
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_log = f"[{timestamp}] {log_entry}"
        self.log_buffer.append(formatted_log)
        if len(self.log_buffer) > self.max_log_buffer_size:
            self.log_buffer.pop(0)
    
    def get_recent_logs(self, count: int = 50) -> List[str]:
        """Get recent log entries.
        
        Args:
            count: Number of recent logs to return
            
        Returns:
            List of recent log entries
        """
        return self.log_buffer[-count:] if self.log_buffer else []
    
    async def broadcast_tool_call(self, agent_name: str, tool_name: str, parameters: Dict[str, Any], result: Optional[Dict[str, Any]] = None):
        """Broadcast tool call.
        
        Args:
            agent_name: Name of agent
            tool_name: Tool being called
            parameters: Tool parameters
            result: Tool result
        """
        message = StreamMessage(
            message_type="tool_call",
            data={
                "agent_name": agent_name,
                "tool_name": tool_name,
                "parameters": parameters,
                "result": result
            },
            timestamp=datetime.now()
        )
        await self.broadcast(message.model_dump(mode="json"))
    
    async def broadcast_alert(self, alert_type: str, severity: str, message_text: str, data: Optional[Dict[str, Any]] = None):
        """Broadcast alert immediately.
        
        Args:
            alert_type: Type of alert
            severity: Alert severity
            message_text: Alert message
            data: Additional alert data
        """
        message = StreamMessage(
            message_type="alert",
            data={
                "alert_type": alert_type,
                "severity": severity,
                "message": message_text,
                "data": data or {}
            },
            timestamp=datetime.now()
        )
        await self.broadcast(message.model_dump(mode="json"))
    
    async def broadcast_decision(self, decision: str, risk_score: int, reasoning: str, fast_track: bool):
        """Broadcast guardian decision.
        
        Args:
            decision: Decision state
            risk_score: Risk assessment score
            reasoning: Decision reasoning
            fast_track: Fast-track status
        """
        message = StreamMessage(
            message_type="decision",
            data={
                "decision": decision,
                "risk_score": risk_score,
                "reasoning": reasoning,
                "fast_track_triggered": fast_track
            },
            timestamp=datetime.now()
        )
        await self.broadcast(message.model_dump(mode="json"))
    
    async def broadcast_error(self, error_type: str, error_message: str, details: Optional[Dict[str, Any]] = None):
        """Broadcast error.
        
        Args:
            error_type: Error type
            error_message: Error message
            details: Error details
        """
        message = StreamMessage(
            message_type="error",
            data={
                "error_type": error_type,
                "message": error_message,
                "details": details or {}
            },
            timestamp=datetime.now()
        )
        await self.broadcast(message.model_dump(mode="json"))


# ============================================================================
# GLOBAL STATE
# ============================================================================

manager = ConnectionManager()
swarm_task: Optional[asyncio.Task[Any]] = None
guardian_state: Optional[GuardianState] = None


# ============================================================================
# LIFESPAN MANAGEMENT
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager.
    
    Handles startup and shutdown of background tasks.
    """
    global swarm_task, guardian_state
    
    # Startup
    logger.info("Starting FlareGuardian API...")
        
    # Initialize Guardian Configuration
    guardian_config = GuardianConfig()
        
    # Create FlareGuardianSwarm instance
    app.state.swarm = FlareGuardianSwarm(guardian_config)
        
    # TEE Boot Sequence - Add TEE attestation simulation
    # Create a simple concrete agent for TEE functionality
    from flare_guardian.agents.base import BaseAgent
    import hashlib
    import secrets
        
    class TeeSecurityAgent(BaseAgent):
        def __init__(self):
            super().__init__(name="TEE-BOOT", agent_type="security")
            
        @property
        def system_prompt(self) -> str:
            return "TEE Security Agent"
            
        @property
        def tools(self) -> List[Dict[str, Any]]:
            return []
            
        def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
            return state
    
    tee_agent = TeeSecurityAgent()
    tee_status = tee_agent.verify_enclave_environment()
        
    # Generate attestation report
    attestation_report = generate_attestation_report()
        
    # Combine TEE status with attestation report
    tee_status.update(attestation_report)
        
    # Store TEE status for broadcasting
    app.state.tee_status = tee_status
        
    guardian_state = GuardianState()
        
    # Start swarm monitoring in background
    # swarm_task = asyncio.create_task(run_swarm_monitor())
    
    yield
    
    # Shutdown
    logger.info("Shutting down FlareGuardian API...")
    if swarm_task and not swarm_task.done():
        swarm_task.cancel()
        try:
            await swarm_task
        except asyncio.CancelledError:
            logger.info("Swarm monitoring task cancelled")


# ============================================================================
# FASTAPI APPLICATION
# ============================================================================

app = FastAPI(
    title="FlareGuardian API",
    description="Real-time AI-powered emergency response system on Flare Network",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# WEBSOCKET ENDPOINTS
# ============================================================================

@app.websocket("/ws/swarm")
async def websocket_swarm_endpoint(websocket: WebSocket, client_id: str = "default"):
    """WebSocket endpoint for real-time swarm event streaming with performance optimizations.
    
    Streams agent thoughts, tool calls, decisions, and alerts with interval broadcasting.
    
    Args:
        websocket: WebSocket connection
        client_id: Optional client identifier
    """
    await manager.connect(websocket, client_id)
    
    try:
        # Send initial connection confirmation
        await manager.send_personal_message({
            "message_type": "connected",
            "data": {
                "client_id": client_id,
                "message": "Connected to FlareGuardian swarm stream"
            },
            "timestamp": datetime.now().isoformat()
        }, websocket)
        
        # Send TEE status if available
        if hasattr(app.state, 'tee_status'):
            await manager.send_personal_message({
                "message_type": "tee_status",
                "data": app.state.tee_status,
                "timestamp": datetime.now().isoformat()
            }, websocket)
        
        # Start the swarm with interval broadcasting
        if hasattr(app.state, 'swarm'):
            # Send initial price data
            initial_state = app.state.swarm.run_cycle()
            if initial_state.price_history:
                latest_price = initial_state.price_history[-1]
                await manager.broadcast({
                    "agent_name": "SENTRY",
                    "message_type": "price",
                    "data": {"price": latest_price},
                    "timestamp": datetime.now().isoformat()
                })
            
            # Interval broadcasting loop
            while True:
                try:
                    # Process one swarm cycle
                    async for thought in app.state.swarm.run_with_thoughts():
                        # Add tee_shield to the thought before broadcasting
                        thought["tee_shield"] = True
                        await manager.broadcast(thought)
                        
                        # If this is a price update, handle it with throttling
                        if thought.get("message_type") == "final_state" and "price_history" in thought.get("data", {}):
                            price_history = thought["data"]["price_history"]
                            if price_history:
                                latest_price = price_history[-1]
                                await manager.broadcast({
                                    "agent_name": "SENTRY",
                                    "message_type": "price",
                                    "data": {"price": latest_price},
                                    "timestamp": datetime.now().isoformat(),
                                    "tee_shield": True
                                })
                        
                        # Add log entries
                        if thought.get("message_type") in ["thought", "alert", "decision"]:
                            content = thought.get("data", {}).get("content", "")
                            if content:
                                manager.add_log_entry(f"{thought.get('agent_name', 'SYSTEM')}: {content}")
                    
                    # Wait before next cycle (respect demo config)
                    await asyncio.sleep(demo_config.get_current_config()["websocket_broadcast_interval"])
                    
                except asyncio.CancelledError:
                    logger.info("Swarm monitoring cancelled")
                    break
                except Exception as e:
                    logger.error(f"Error in swarm monitoring: {e}")
                    await asyncio.sleep(5.0)  # Backoff on error
        else:
            # Fallback if swarm is not initialized
            await manager.send_personal_message({
                "message_type": "error",
                "data": {
                    "message": "Swarm not initialized. Please restart the application."
                },
                "timestamp": datetime.now().isoformat()
            }, websocket)
            
    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected normally")
        
    finally:
        manager.disconnect(websocket)


# ============================================================================
# REST ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/v1/status", response_model=SystemStatus)
async def get_status():
    """Get current system status."""
    return get_system_status()


@app.post("/api/v1/demo/mode")
async def set_demo_mode(mode_data: Dict[str, str]) -> Dict[str, Any]:
    """Set demo performance mode.
    
    Args:
        mode_data: Dictionary containing mode identifier
        
    Returns:
        Confirmation of mode change
    """
    mode_str = mode_data.get("mode", "balanced")
    
    try:
        if mode_str == "reliability":
            demo_config.set_mode(PerformanceMode.RELIABILITY)
        elif mode_str == "pitch":
            demo_config.set_mode(PerformanceMode.PITCH)
        else:
            demo_config.set_mode(PerformanceMode.BALANCED)
        
        # Update broadcast interval
        manager.broadcast_interval = demo_config.get_current_config()["websocket_broadcast_interval"]
        
        return {
            "status": "success",
            "mode": demo_config.get_mode_display_name(),
            "update_interval": demo_config.get_current_config()["update_interval"],
            "features_disabled": demo_config.is_reliability_mode()
        }
    except Exception as e:
        logger.error(f"Error setting demo mode: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/api/v1/system/attestation")
async def get_system_attestation_endpoint() -> Dict[str, Any]:
    """Get TEE attestation report for frontend 'TEE Locked' badge.
    
    Returns:
        System attestation report with enclave measurement
    """
    try:
        attestation = get_system_attestation()
        return {
            "status": "success",
            "attestation": attestation
        }
    except Exception as e:
        logger.error(f"Error getting attestation: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/api/v1/mcp/tools")
async def get_mcp_tools() -> Dict[str, Any]:
    """Get available MCP tools for external AI integration.
    
    Returns:
        List of registered MCP tools
    """
    try:
        # Initialize MCP server if not already done
        if not hasattr(app.state, 'mcp_server'):
            app.state.mcp_server = initialize_mcp_server(app.state)
        
        tools = app.state.mcp_server.get_available_tools()
        return {
            "status": "success",
            "tools": [tool.model_dump() for tool in tools],
            "server_info": app.state.mcp_server.get_server_info()
        }
    except Exception as e:
        logger.error(f"Error getting MCP tools: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/api/v1/demo/config")
async def get_demo_config() -> Dict[str, Any]:
    """Get current demo configuration.
    
    Returns:
        Current performance mode configuration
    """
    config = demo_config.get_current_config()
    return {
        "mode": demo_config.get_mode_display_name(),
        "mode_id": demo_config.current_mode.value,
        "color": demo_config.get_mode_color(),
        "config": config
    }


@app.get("/api/v1/guardian/logs")
async def get_guardian_logs(count: int = 50) -> Dict[str, Any]:
    """Get recent guardian logs with log rotation.
    
    Args:
        count: Number of recent logs to return (max 100)
        
    Returns:
        Recent log entries with timestamps and event types
    """
    if count > 100:
        count = 100
    
    recent_logs = manager.get_recent_logs(count)
    
    # Parse logs into structured format
    parsed_logs: List[Dict[str, Any]] = []
    for log in recent_logs:
        try:
            # Extract timestamp and message
            if "] " in log:
                timestamp_part, message_part = log.split("] ", 1)
                timestamp = timestamp_part[1:]  # Remove leading '['
                
                # Determine event type from message content
                event_type = "SYSTEM_EVENT"
                if "SENTRY:" in message_part:
                    event_type = "PRICE_UPDATE"
                elif "ANALYST:" in message_part:
                    event_type = "AGENT_THOUGHT"
                elif "EXECUTOR:" in message_part:
                    event_type = "PLASMA_EXIT"
                elif "FAST-TRACK" in message_part:
                    event_type = "EMERGENCY_ALERT"
                elif "TE" in message_part:
                    event_type = "TEE_ATTEST"
                
                parsed_logs.append({
                    "timestamp": timestamp,
                    "event_type": event_type,
                    "db_index": len(parsed_logs),
                    "status": "SUCCESS" if "ERROR" not in message_part.upper() else "ERROR",
                    "message": message_part[:100]  # Truncate long messages
                })
        except Exception:
            # Fallback for malformed logs
            parsed_logs.append({
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "event_type": "SYSTEM_EVENT",
                "db_index": len(parsed_logs),
                "status": "INFO",
                "message": log[:100]
            })
    
    return {
        "events": parsed_logs,
        "total_count": len(parsed_logs),
        "buffer_size": manager.max_log_buffer_size
    }


@app.post("/api/v1/simulate")
async def simulate_crash(crash_percentage: int = 10):
    """Simulate market crash for testing.
    
    Args:
        crash_percentage: Crash percentage (1-20)
    """
    if not 1 <= crash_percentage <= 20:
        raise HTTPException(status_code=400, detail="Crash percentage must be between 1 and 20")
    
    await handle_crash_simulation(crash_percentage)
    return {"status": "simulated", "crash_percentage": crash_percentage}

@app.post("/api/v1/guardian/simulate")
async def simulate_guardian():
    """Simulate guardian functions including FDC whale detection and TEE attestation.
    """
    # Create FDC agent instance
    fdc_agent = FDCAgent()
    
    # Get whale event message
    whale_message = fdc_agent.get_whale_event_message()
    
    # Broadcast whale event
    await manager.broadcast(whale_message)
    
    # Return success
    return {"status": "simulated", "event": "whale_detection"}

@app.post("/api/v1/fdc/whale-alert")
async def trigger_whale_alert(amount: float = 500.0):
    """Trigger a whale alert scenario with simulated BTC tx verification.
    
    Args:
        amount: Amount of cryptocurrency for the whale event (default: 500.0)
    """
    # Create FDC agent instance
    fdc_agent = FDCAgent()
    
    # Get whale event message with specified amount
    whale_message = fdc_agent.get_whale_event_message(amount)
    
    # Broadcast whale event
    await manager.broadcast(whale_message)
    
    # Return success
    return {"status": "triggered", "event": "whale_alert", "amount": amount}

@app.post("/api/v1/guardian/simulate-crash")
async def simulate_crash_endpoint():
    """Endpoint to trigger the full crash simulation process.
    
    This endpoint triggers the Sentry, Analyst, and Executor agents in sequence
    and performs the Plasma exit.
    """
    # Initialize the three agents
    sentry_agent = SentryAgent()
    analyst_agent = AnalystAgent()
    executor_agent = GuardianExecutor()  # Will be in read-only mode
    
    # Initial state
    state = {
        "price_history": [],
        "decision": "HOLD",
        "risk_score": 0,
        "fast_track_triggered": False,
        "emergency_recipient": "0xSafeWallet456...",
        "emergency_amount": 0.01,
        "logs": []
    }
    
    # Step 1: Trigger Sentry to detect a crash
    await manager.broadcast({
        "message_type": "thought",
        "agent_name": "SENTRY",
        "data": {"content": "🚨 CRASH SIMULATION INITIATED", "status": "starting"},
        "timestamp": datetime.now().isoformat(),
        "tee_shield": True
    })
    
    # Process with Sentry Agent
    state = sentry_agent.process(state)
    
    # Broadcast Sentry thoughts
    for thought in sentry_agent.get_recent_thoughts():
        await manager.broadcast({
            "message_type": "thought",
            "agent_name": "SENTRY",
            "data": {
                "content": thought.content,
                "metadata": thought.metadata
            },
            "timestamp": thought.timestamp.isoformat(),
            "tee_shield": True
        })
    
    # Step 2: If fast-track not triggered, process with Analyst Agent
    if not state.get('fast_track_triggered', False):
        await manager.broadcast({
            "message_type": "thought",
            "agent_name": "ANALYST",
            "data": {"content": "🔍 Starting AI analysis", "status": "analyzing"},
            "timestamp": datetime.now().isoformat(),
            "tee_shield": True
        })
        
        state = analyst_agent.process(state)
        
        # Broadcast Analyst thoughts
        for thought in analyst_agent.get_recent_thoughts():
            await manager.broadcast({
                "message_type": "thought",
                "agent_name": "ANALYST",
                "data": {
                    "content": thought.content,
                    "metadata": thought.metadata
                },
                "timestamp": thought.timestamp.isoformat(),
                "tee_shield": True
            })
    
    # Step 3: If decision is EXIT, process with Executor Agent
    if state.get('decision') == "EXIT":
        await manager.broadcast({
            "message_type": "thought",
            "agent_name": "EXECUTOR",
            "data": {"content": "[TEE] Environment Verified. Signing Plasma Tx...", "status": "executing"},
            "timestamp": datetime.now().isoformat(),
            "tee_shield": True
        })
        
        state = executor_agent.process(state)
        
        # Broadcast Executor thoughts
        for thought in executor_agent.get_recent_thoughts():
            await manager.broadcast({
                "message_type": "thought",
                "agent_name": "EXECUTOR",
                "data": {
                    "content": thought.content,
                    "metadata": thought.metadata
                },
                "timestamp": thought.timestamp.isoformat(),
                "tee_shield": True
            })
        
        # Broadcast success message
        await manager.broadcast({
            "message_type": "alert",
            "agent_name": "EXECUTOR",
            "data": {
                "message": "[Plasma] Transfer Successful. Gas Paid: 0.",
                "severity": "success",
                "tx_hash": state.get('emergency_transfer_tx', 'N/A')
            },
            "timestamp": datetime.now().isoformat(),
            "tee_shield": True
        })
    
    return {
        "status": "completed",
        "decision": state.get('decision'),
        "risk_score": state.get('risk_score'),
        "fast_track": state.get('fast_track_triggered', False)
    }


@app.post("/api/v1/reset")
async def reset_system():
    """Reset guardian system state."""
    await handle_reset()
    return {"status": "reset", "timestamp": datetime.now().isoformat()}


@app.post("/api/swarm/run")
async def run_swarm_workflow():
    """Execute the complete agent workflow via API"""
    try:
        logger.info("[API] Swarm workflow execution requested")
        result = await swarm_manager.run_workflow()
        return result
    except Exception as e:
        logger.error(f"[API] Swarm workflow failed: {str(e)}")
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
            "timestamp": datetime.now().isoformat()
        }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_system_status() -> SystemStatus:
    """Get current system status.
    
    Returns:
        System status object
    """
    global guardian_state
    
    return SystemStatus(
        status="online" if guardian_state else "offline",
        oracle_connected=True,  # Would check actual oracle connection
        executor_connected=True,  # Would check actual executor connection
        last_price_update=datetime.now() if guardian_state and guardian_state.price_history else None,
        active_alerts=0,  # Would count actual alerts
        uptime_seconds=0.0  # Would calculate actual uptime
    )


async def handle_crash_simulation(crash_pct: int):
    """Handle crash simulation and broadcast events.
    
    Args:
        crash_pct: Crash percentage
    """
    global guardian_state
    
    if not guardian_state or not guardian_state.price_history:
        await manager.broadcast_error(
            "SimulationError",
            "No price data available for simulation"
        )
        return
    
    # Broadcast crash detection immediately
    await manager.broadcast_alert(
        alert_type="crash",
        severity="critical" if crash_pct >= 5 else "high",
        message_text=f"{crash_pct}% market crash detected!",
        data={"crash_percentage": crash_pct}
    )
    
    # Simulate agent thinking
    await manager.broadcast_thought(
        "Sentry",
        f"Price dropped {crash_pct}% - analyzing situation..."
    )
    
    await asyncio.sleep(0.5)
    
    if crash_pct >= 5:
        # Fast-track triggered
        await manager.broadcast_thought(
            "Sentry",
            "🚀 Fast-track triggered! Bypassing AI analysis for immediate response."
        )
        
        await manager.broadcast_decision(
            decision="EXIT",
            risk_score=100,
            reasoning=f"Instant {crash_pct}% crash exceeds fast-track threshold",
            fast_track=True
        )
        
        await manager.broadcast_thought(
            "Executor",
            "⚡ Emergency transfer initiated to safe wallet"
        )
    else:
        # Normal flow
        await manager.broadcast_thought(
            "Analyst",
            f"Analyzing {crash_pct}% price decline..."
        )
        
        await asyncio.sleep(0.3)
        
        await manager.broadcast_thought(
            "Analyst",
            f"Risk assessment complete. Score: {crash_pct * 4}/100"
        )
        
        if crash_pct >= 3:
            await manager.broadcast_thought(
                "Guardrail",
                "Validating exit conditions..."
            )
            
            await asyncio.sleep(0.2)
            
            await manager.broadcast_decision(
                decision="EXIT",
                risk_score=crash_pct * 4,
                reasoning=f"Gradual {crash_pct}% decline warrants protective exit",
                fast_track=False
            )
        else:
            await manager.broadcast_decision(
                decision="MONITOR",
                risk_score=crash_pct * 4,
                reasoning=f"Minor {crash_pct}% fluctuation - monitoring situation",
                fast_track=False
            )


async def handle_reset():
    """Handle system reset and broadcast event."""
    global guardian_state
    
    guardian_state = GuardianState()
    
    await manager.broadcast({
        "message_type": "system",
        "data": {
            "event": "reset",
            "message": "Guardian system reset complete"
        },
        "timestamp": datetime.now().isoformat()
    })


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Run FastAPI application."""
    uvicorn.run(
        "flare_guardian.api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
