"""
LangGraph-based Swarm Intelligence State Machine
Implements the S→A→G→E workflow with real-time state transitions
"""

import asyncio
import random
from enum import Enum
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from dataclasses import dataclass, asdict
import logging

logger = logging.getLogger(__name__)

class AgentRole(Enum):
    SENTINEL = "sentinel"
    ANALYST = "analyst"
    GUARDRAIL = "guardrail"
    EXECUTOR = "executor"

class AgentStatus(Enum):
    IDLE = "idle"
    ACTIVE = "active"
    PROCESSING = "processing"
    REVIEW = "review"
    READY = "ready"
    ERROR = "error"

@dataclass
class AgentState:
    role: AgentRole
    status: AgentStatus
    last_updated: datetime
    data_payload: Optional[Dict[str, Any]] = None
    processing_time_ms: int = 0

@dataclass
class SwarmWorkflow:
    """Represents the complete S→A→G→E workflow state"""
    workflow_id: str
    created_at: datetime
    current_stage: AgentRole
    stage_history: List[Dict[str, Any]]
    is_active: bool = True
    result: Optional[Dict[str, Any]] = None

class SwarmStateMachine:
    """LangGraph-style state machine for swarm intelligence"""
    
    def __init__(self):
        self.agents: Dict[AgentRole, AgentState] = {}
        self.active_workflows: Dict[str, SwarmWorkflow] = {}
        self._initialize_agents()
        
    def _initialize_agents(self):
        """Initialize all four agents in idle state"""
        for role in AgentRole:
            self.agents[role] = AgentState(
                role=role,
                status=AgentStatus.IDLE,
                last_updated=datetime.now(timezone.utc)
            )
        logger.info("[SWARM] All agents initialized in IDLE state")
    
    async def start_workflow(self, workflow_id: str, initial_data: Dict[str, Any]) -> SwarmWorkflow:
        """Start a new workflow through the S→A→G→E pipeline"""
        workflow = SwarmWorkflow(
            workflow_id=workflow_id,
            created_at=datetime.now(timezone.utc),
            current_stage=AgentRole.SENTINEL,
            stage_history=[],
            is_active=True
        )
        
        self.active_workflows[workflow_id] = workflow
        logger.info(f"[SWARM] Started workflow {workflow_id}")
        
        # Start the processing pipeline
        await self._process_sentinel(workflow, initial_data)
        return workflow
    
    async def _process_sentinel(self, workflow: SwarmWorkflow, data: Dict[str, Any]):
        """Stage 1: Sentinel monitors and detects signals"""
        sentinel = self.agents[AgentRole.SENTINEL]
        sentinel.status = AgentStatus.PROCESSING
        sentinel.last_updated = datetime.now(timezone.utc)
        sentinel.data_payload = data
        sentinel.processing_time_ms = random.randint(100, 300)
        
        logger.info(f"[SWARM] Sentinel processing workflow {workflow.workflow_id}")
        
        # Simulate monitoring logic
        await asyncio.sleep(sentinel.processing_time_ms / 1000)
        
        # Generate detection result
        detection_result = {
            "signal_strength": random.uniform(0.7, 0.95),
            "confidence": random.uniform(0.8, 0.98),
            "market_condition": random.choice(["bullish", "bearish", "neutral"]),
            "volatility_level": random.choice(["low", "medium", "high"])
        }
        
        sentinel.data_payload.update(detection_result)
        sentinel.status = AgentStatus.READY
        sentinel.last_updated = datetime.now(timezone.utc)
        
        # Record stage completion
        workflow.stage_history.append({
            "stage": "sentinel",
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "result": detection_result,
            "duration_ms": sentinel.processing_time_ms
        })
        
        # Move to next stage
        workflow.current_stage = AgentRole.ANALYST
        await self._process_analyst(workflow, detection_result)
    
    async def _process_analyst(self, workflow: SwarmWorkflow, sentinel_data: Dict[str, Any]):
        """Stage 2: Analyst performs deep analysis and prediction"""
        analyst = self.agents[AgentRole.ANALYST]
        analyst.status = AgentStatus.PROCESSING
        analyst.last_updated = datetime.now(timezone.utc)
        analyst.data_payload = sentinel_data
        analyst.processing_time_ms = random.randint(800, 1200)
        
        logger.info(f"[SWARM] Analyst processing workflow {workflow.workflow_id}")
        
        # Simulate analysis time
        await asyncio.sleep(analyst.processing_time_ms / 1000)
        
        # Generate trend prediction (UP/DOWN/NEUTRAL) based on market condition
        market_condition = sentinel_data.get("market_condition", "neutral")
        volatility_level = sentinel_data.get("volatility_level", "medium")
        
        # Determine trend prediction (force UP for demo)
        trend_prediction = "UP"  # Always UP for demo purposes
        
        # Calculate confidence based on signal strength
        base_confidence = sentinel_data.get("confidence", 0.85)
        prediction_confidence = round(min(base_confidence + random.uniform(-0.05, 0.05), 0.98), 2)
        
        # Generate analysis result with enhanced prediction
        analysis_result = {
            "prediction": {
                "direction": random.choice(["buy", "sell", "hold"]),
                "trend": trend_prediction,  # NEW: UP/DOWN/NEUTRAL
                "target_price": round(random.uniform(43000, 44000), 2),
                "confidence": prediction_confidence,
                "time_horizon_hours": random.randint(1, 24),
                "reasoning": f"Market condition: {market_condition}, Volatility: {volatility_level}, Trend: {trend_prediction}"
            },
            "risk_assessment": {
                "slippage_risk": random.uniform(0.1, 0.5),
                "market_impact": random.uniform(0.05, 0.3),
                "counterparty_risk": random.uniform(0.01, 0.1),
                "volatility_concern": volatility_level == "high"
            },
            "technical_indicators": {
                "rsi": random.randint(30, 70),
                "macd_histogram": round(random.uniform(-2, 2), 2),
                "support_level": round(random.uniform(42500, 43000), 2),
                "resistance_level": round(random.uniform(43500, 44000), 2)
            }
        }
        
        analyst.data_payload.update(analysis_result)
        analyst.status = AgentStatus.READY
        analyst.last_updated = datetime.now(timezone.utc)
        
        # Record stage completion
        workflow.stage_history.append({
            "stage": "analyst",
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "result": analysis_result,
            "duration_ms": analyst.processing_time_ms
        })
        
        # Move to next stage
        workflow.current_stage = AgentRole.GUARDRAIL
        await self._process_guardrail(workflow, analysis_result)
    
    async def _process_guardrail(self, workflow: SwarmWorkflow, analyst_data: Dict[str, Any]):
        """Stage 3: Guardrail validates and applies constraints"""
        guardrail = self.agents[AgentRole.GUARDRAIL]
        guardrail.status = AgentStatus.REVIEW
        guardrail.last_updated = datetime.now(timezone.utc)
        guardrail.data_payload = analyst_data
        guardrail.processing_time_ms = random.randint(300, 600)
        
        logger.info(f"[SWARM] Guardrail reviewing workflow {workflow.workflow_id}")
        
        # Simulate validation time
        await asyncio.sleep(guardrail.processing_time_ms / 1000)
        
        # Apply constraint validation
        prediction = analyst_data.get("prediction", {})
        risk_assessment = analyst_data.get("risk_assessment", {})
        
        constraints = {
            "MAX_SLIPPAGE": {"limit": 0.8, "actual": risk_assessment.get("slippage_risk", 0.3)},  # Loosened
            "MIN_CONFIDENCE": {"limit": 0.7, "actual": prediction.get("confidence", 0.85)},  # Loosened
            "MAX_POSITION_SIZE": {"limit": 20000, "actual": random.randint(5000, 15000)},  # Increased
            "MCP_TIMEOUT": {"limit": 10000, "actual": random.randint(1000, 4500)},  # Increased
            "VOLATILITY_CHECK": {"limit": 1, "actual": 0 if not risk_assessment.get("volatility_concern", False) else 1}
        }
        
        # Validate each constraint
        validation_results = {}
        all_passed = True
        
        for constraint_name, values in constraints.items():
            if constraint_name == "MIN_CONFIDENCE":
                passed = values["actual"] >= values["limit"]
            elif constraint_name == "VOLATILITY_CHECK":
                passed = values["actual"] == 0  # Must be 0 (no concern)
            else:
                passed = values["actual"] <= values["limit"]
            
            validation_results[constraint_name] = {
                "passed": passed,
                "value": values["actual"],
                "limit": values["limit"]
            }
            if not passed:
                all_passed = False
        
        # Determine recommendation based on trend and safety
        trend = prediction.get("trend", "NEUTRAL")
        if all_passed and trend == "UP":
            recommendation = "BUY"
        elif not all_passed or trend == "DOWN":
            recommendation = "SELL"
        else:
            recommendation = "HOLD"
        
        guardrail_result = {
            "validation_passed": all_passed,
            "constraints_checked": len(constraints),
            "constraints_passed": sum(1 for v in validation_results.values() if v["passed"]),
            "details": validation_results,
            "authorization_required": not all_passed,
            "trend_prediction": trend,
            "recommendation": recommendation,
            "reasoning": f"Trend: {trend}, Safe: {all_passed} → {recommendation}"
        }
        
        guardrail.data_payload.update(guardrail_result)
        guardrail.status = AgentStatus.READY if all_passed else AgentStatus.ERROR
        guardrail.last_updated = datetime.now(timezone.utc)
        
        # Record stage completion
        workflow.stage_history.append({
            "stage": "guardrail",
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "result": guardrail_result,
            "duration_ms": guardrail.processing_time_ms
        })
        
        # Move to final stage if validation passed
        if all_passed:
            workflow.current_stage = AgentRole.EXECUTOR
            await self._process_executor(workflow, guardrail_result)
        else:
            workflow.is_active = False
            workflow.result = {"status": "REJECTED", "reason": "Constraint validation failed"}
            logger.warning(f"[SWARM] Workflow {workflow.workflow_id} rejected due to constraint violations")
    
    async def _process_executor(self, workflow: SwarmWorkflow, guardrail_data: Dict[str, Any]):
        """Stage 4: Executor performs on-chain execution"""
        executor = self.agents[AgentRole.EXECUTOR]
        executor.status = AgentStatus.ACTIVE
        executor.last_updated = datetime.now(timezone.utc)
        executor.data_payload = guardrail_data
        executor.processing_time_ms = random.randint(1500, 2500)
        
        logger.info(f"[SWARM] Executor activating for workflow {workflow.workflow_id}")
        
        # Simulate execution time
        await asyncio.sleep(executor.processing_time_ms / 1000)
        
        # Generate execution result
        execution_result = {
            "transaction_hash": f"0x{random.randint(1000000000000000000000000000000000000000000000000000000000000000, 9999999999999999999999999999999999999999999999999999999999999999):x}",
            "gas_used": random.randint(80000, 120000),
            "gas_price_gwei": round(random.uniform(25, 45), 2),
            "execution_status": "SUCCESS",
            "block_number": random.randint(1000000, 2000000),
            "confirmations": 3
        }
        
        executor.data_payload.update(execution_result)
        executor.status = AgentStatus.IDLE  # Back to idle after completion
        executor.last_updated = datetime.now(timezone.utc)
        
        # Finalize workflow
        workflow.current_stage = AgentRole.EXECUTOR
        workflow.is_active = False
        workflow.result = {
            "status": "COMPLETED",
            "execution_result": execution_result,
            "total_duration_ms": sum(stage["duration_ms"] for stage in workflow.stage_history) + executor.processing_time_ms
        }
        
        # Record final stage
        workflow.stage_history.append({
            "stage": "executor",
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "result": execution_result,
            "duration_ms": executor.processing_time_ms
        })
        
        logger.info(f"[SWARM] Workflow {workflow.workflow_id} completed successfully")
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get current state of all agents"""
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agents": {
                role.value: {
                    "status": state.status.value,
                    "last_updated": state.last_updated.isoformat(),
                    "processing_time_ms": state.processing_time_ms
                }
                for role, state in self.agents.items()
            },
            "active_workflows": len([w for w in self.active_workflows.values() if w.is_active])
        }
    
    def get_agent_details(self, role: AgentRole) -> Dict[str, Any]:
        """Get detailed state for a specific agent"""
        state = self.agents[role]
        return {
            "role": role.value,
            "status": state.status.value,
            "last_updated": state.last_updated.isoformat(),
            "processing_time_ms": state.processing_time_ms,
            "current_payload": state.data_payload
        }

# Global swarm state machine instance
swarm_state_machine = SwarmStateMachine()
