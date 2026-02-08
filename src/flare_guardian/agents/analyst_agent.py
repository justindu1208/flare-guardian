"""Analyst Agent for FlareGuardian.

Uses Gemini AI to analyze price trends and assess risk.
"""

from typing import Dict, Any, List
import logging
import json
import os
import google.generativeai as genai
from datetime import datetime
from flare_guardian.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class AnalystAgent(BaseAgent):
    """Analyst agent: Uses Gemini AI to analyze price trends and assess risk."""
    
    def __init__(self):
        super().__init__(name="ANALYST", agent_type="analysis")
        self.gemini_model = "gemini-2.0-flash-exp"
        
        # Configure Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
        else:
            logger.warning("GEMINI_API_KEY not configured")
    
    @property
    def system_prompt(self) -> str:
        return """You are the ANALYST agent for FlareGuardian. Your role is to analyze market trends using AI and provide risk assessments and strategic recommendations."""
    
    @property
    def tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "analyze_market_trends",
                "description": "Analyze market trends using AI",
                "parameters": {
                    "data": {"type": "object", "description": "Market data to analyze"}
                },
                "returns": {"type": "object", "description": "Analysis results"}
            }
        ]
    
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze price trends and assess risk using AI."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Skip if fast-track already triggered
        if state.get('fast_track_triggered', False):
            state.setdefault('logs', []).append(f"[{timestamp}] ANALYST: Skipped (fast-track active)")
            return state
        
        try:
            # Need at least 3 prices for trend analysis
            price_history = state.get('price_history', [])
            if len(price_history) < 3:
                state.setdefault('logs', []).append(f"[{timestamp}] ANALYST: Insufficient data for analysis")
                return state
            
            # Calculate recent price change
            recent_prices = price_history[-3:]
            first_price = recent_prices[0]
            last_price = recent_prices[-1]
            price_change = (last_price - first_price) / first_price
            
            # Build AI analysis prompt
            prompt = f"""You are a financial risk analyst for FlareGuardian, an AI-powered emergency response system.

Current BTC/USD Price History (most recent 3 samples):
{json.dumps([f"${p:,.2f}" for p in recent_prices], indent=2)}

Price Change: {price_change*100:.2f}%

TASK: Analyze this trend and provide:
1. Risk Score (0-100): How concerning is this pattern?
2. Decision: Should we HOLD, MONITOR (heightened alert), or EXIT (emergency)?
3. Reasoning: Brief explanation (2-3 sentences max)

CONTEXT:
- A drop > 2% over these 3 samples should be flagged as high risk
- We're protecting user assets on Flare blockchain
- Fast, decisive action is better than hesitation in extreme scenarios

Respond in JSON format:
{{
  "risk_score": <0-100>,
  "decision": "<HOLD|MONITOR|EXIT>",
  "reasoning": "<brief explanation>"
}}"""
            
            # Configure Gemini if needed
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
            
            model = genai.GenerativeModel(self.gemini_model)
            
            # Generate analysis
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Parse JSON response (handle markdown code blocks)
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(response_text)
            
            # Update state with AI decision
            state['risk_score'] = int(analysis["risk_score"])
            state['decision'] = analysis["decision"]
            
            analysis_msg = (
                f"[{timestamp}] ANALYST: Risk={state['risk_score']}/100, "
                f"Decision={state['decision']}, Reasoning: {analysis['reasoning']}"
            )
            state.setdefault('logs', []).append(analysis_msg)
            logger.info(analysis_msg)
            
            self.record_thought(
                "analysis",
                f"Risk assessed at {state['risk_score']}/100, decision: {state['decision']}",
                metadata={
                    "risk_score": state['risk_score'],
                    "decision": state['decision'],
                    "reasoning": analysis['reasoning']
                }
            )
            
            return state
            
        except Exception as e:
            error_msg = f"[{timestamp}] ANALYST ERROR: {e}"
            state.setdefault('logs', []).append(error_msg)
            logger.error(error_msg, exc_info=True)
            
            # Fallback to rule-based logic
            price_history = state.get('price_history', [])
            if len(price_history) >= 3:
                recent_prices = price_history[-3:]
                price_change = (recent_prices[-1] - recent_prices[0]) / recent_prices[0]
                
                if price_change <= -0.02:  # 2% drop
                    state['risk_score'] = 75
                    state['decision'] = "EXIT"
                    state.setdefault('logs', []).append(f"[{timestamp}] ANALYST: Fallback to rule-based (drop={price_change*100:.2f}%)")
                    
                    self.record_thought(
                        "analysis",
                        f"Fallback analysis: risk score 75, decision EXIT due to {price_change*100:.2f}% drop",
                        metadata={"risk_score": 75, "decision": "EXIT", "price_change": price_change}
                    )
            
            return state