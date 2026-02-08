"""FlareGuardian Streamlit Dashboard - AI-Powered Emergency Response System.

Real-time monitoring and control interface for FlareGuardian's multi-agent swarm.
"""

import streamlit as st
import time
import os
from datetime import datetime

from flare_guardian.agents.swarm import (
    FlareGuardianSwarm,
    GuardianConfig,
    GuardianState
)


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="FlareGuardian Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    """Initialize Streamlit session state."""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.guardian_state = GuardianState()
        st.session_state.execution_history = []
        st.session_state.crash_simulated = False
        st.session_state.auto_refresh = True
        
        # Initialize guardian components
        config = GuardianConfig(
            emergency_recipient=os.getenv("EMERGENCY_RECIPIENT", "0x0000000000000000000000000000000000000000"),
            emergency_amount_xpl=float(os.getenv("EMERGENCY_AMOUNT", "0.01")),
            gemini_api_key=os.getenv("GEMINI_API_KEY")
        )
        
        private_key = os.getenv("PLASMA_PRIVATE_KEY")
        
        try:
            st.session_state.swarm = FlareGuardianSwarm(config, private_key=private_key)
            st.session_state.oracle_connected = True
        except Exception as e:
            st.session_state.oracle_connected = False
            st.session_state.connection_error = str(e)


# ============================================================================
# STYLING
# ============================================================================

def apply_custom_css():
    """Apply custom CSS styling."""
    st.markdown("""
    <style>
    /* Main container */
    .main {
        background-color: #0e1117;
    }
    
    /* Giant price display */
    .giant-price {
        font-size: 96px;
        font-weight: bold;
        text-align: center;
        margin: 30px 0;
        background: linear-gradient(135deg, #58a6ff 0%, #a371f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 30px rgba(88, 166, 255, 0.3);
        animation: glow 3s ease-in-out infinite;
    }
    
    .giant-price.crashed {
        background: linear-gradient(135deg, #f85149 0%, #da3633 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shake 0.5s infinite;
    }
    
    @keyframes glow {
        0%, 100% { filter: brightness(1); }
        50% { filter: brightness(1.2); }
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    /* Risk gauge */
    .risk-gauge-container {
        background: linear-gradient(135deg, #1e2329 0%, #2d3748 100%);
        border: 2px solid #4a5568;
        border-radius: 15px;
        padding: 30px;
        text-align: center;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.4);
    }
    
    .risk-score {
        font-size: 72px;
        font-weight: bold;
        margin: 20px 0;
    }
    
    .risk-low { color: #3fb950; }
    .risk-medium { color: #d29922; }
    .risk-high { color: #f85149; }
    
    .risk-label {
        font-size: 24px;
        color: #8b949e;
        margin-bottom: 10px;
    }
    
    /* AI Thinking Stream */
    .ai-stream {
        background-color: #0d1117;
        border: 2px solid #30363d;
        border-radius: 12px;
        padding: 20px;
        font-family: 'Courier New', monospace;
        font-size: 14px;
        color: #c9d1d9;
        height: 500px;
        overflow-y: auto;
        margin: 20px 0;
    }
    
    .ai-stream::-webkit-scrollbar {
        width: 10px;
    }
    
    .ai-stream::-webkit-scrollbar-track {
        background: #161b22;
    }
    
    .ai-stream::-webkit-scrollbar-thumb {
        background: #30363d;
        border-radius: 5px;
    }
    
    /* Message bubbles */
    .msg-sentry {
        color: #58a6ff;
        padding: 8px 0;
        animation: fadeIn 0.5s;
    }
    
    .msg-analyst {
        color: #a371f7;
        padding: 8px 0;
        animation: fadeIn 0.5s;
    }
    
    .msg-guardrail {
        color: #f0883e;
        padding: 8px 0;
        animation: fadeIn 0.5s;
    }
    
    .msg-executor {
        color: #3fb950;
        padding: 8px 0;
        animation: fadeIn 0.5s;
    }
    
    .msg-fasttrack {
        color: #f85149;
        font-weight: bold;
        font-size: 16px;
        padding: 12px;
        background: rgba(248, 81, 73, 0.1);
        border-left: 4px solid #f85149;
        margin: 10px 0;
        animation: slideIn 0.5s;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideIn {
        from { transform: translateX(-20px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    /* Crash simulator */
    .crash-button {
        background: linear-gradient(135deg, #da3633 0%, #f85149 100%);
        color: white;
        font-size: 24px;
        font-weight: bold;
        padding: 20px 40px;
        border-radius: 12px;
        border: none;
        cursor: pointer;
        box-shadow: 0 8px 16px rgba(218, 54, 51, 0.4);
        transition: all 0.3s;
    }
    
    .crash-button:hover {
        transform: scale(1.05);
        box-shadow: 0 12px 24px rgba(218, 54, 51, 0.6);
    }
    
    /* Plasma explorer link */
    .plasma-link {
        background: linear-gradient(135deg, #238636 0%, #3fb950 100%);
        color: white;
        padding: 12px 24px;
        border-radius: 8px;
        text-decoration: none;
        display: inline-block;
        font-weight: bold;
        margin: 10px 0;
        transition: all 0.3s;
    }
    
    .plasma-link:hover {
        transform: scale(1.05);
        box-shadow: 0 8px 16px rgba(35, 134, 54, 0.4);
    }
    
    /* Fast-track fullscreen alert */
    .fullscreen-alert {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(218, 54, 51, 0.95);
        z-index: 9999;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        animation: flashAlert 0.5s;
    }
    
    .fullscreen-alert h1 {
        font-size: 120px;
        color: white;
        text-shadow: 0 0 50px rgba(255, 255, 255, 0.8);
        animation: pulse 1s infinite;
    }
    
    @keyframes flashAlert {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.8; }
    }
    
    /* Status badges */
    .status-secure {
        background-color: #238636;
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 16px;
        display: inline-block;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================================
# UI COMPONENTS
# ============================================================================

def render_header():
    """Render dashboard header."""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.title("🛡️ FlareGuardian Dashboard")
        st.markdown("*AI-Powered Emergency Response System on Flare Network*")
    
    with col2:
        if st.session_state.oracle_connected:
            st.markdown('<span class="status-secure">● TEE SECURE</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-critical">● DISCONNECTED</span>', unsafe_allow_html=True)


def render_giant_price_display():
    """Render giant FTSO price display."""
    state = st.session_state.guardian_state
    
    if state.price_history:
        current_price = state.price_history[-1]
        
        # Check if crashed
        css_class = "crashed" if state.fast_track_triggered else ""
        
        st.markdown(f"""
        <div class="giant-price {css_class}">
            ${current_price:,.2f}
        </div>
        <div style="text-align: center; color: #8b949e; font-size: 20px; margin-top: -20px;">
            BTC/USD (FTSO v2)
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="giant-price">
            Loading...
        </div>
        <div style="text-align: center; color: #8b949e; font-size: 20px;">
            Fetching price from Flare...
        </div>
        """, unsafe_allow_html=True)


def render_risk_gauge():
    """Render risk score gauge."""
    state = st.session_state.guardian_state
    risk_score = state.current_risk_score
    
    # Determine risk level
    if risk_score >= 75:
        risk_class = "risk-high"
        risk_label = "CRITICAL RISK"
    elif risk_score >= 40:
        risk_class = "risk-medium"
        risk_label = "ELEVATED RISK"
    else:
        risk_class = "risk-low"
        risk_label = "LOW RISK"
    
    st.markdown(f"""
    <div class="risk-gauge-container">
        <div class="risk-label">Risk Assessment</div>
        <div class="risk-score {risk_class}">{risk_score}</div>
        <div style="font-size: 18px; color: #8b949e;">/ 100</div>
        <div style="font-size: 20px; font-weight: bold; margin-top: 15px; color: inherit;" class="{risk_class}">
            {risk_label}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_ai_thinking_stream():
    """Render AI thinking stream (ChatGPT-style)."""
    st.markdown("### 🤖 AI Agent Thinking Stream")
    
    state = st.session_state.guardian_state
    
    # Build stream content
    stream_content = ""
    
    if not state.logs:
        stream_content = '<div class="msg-sentry">⏳ Initializing agents...</div>'
    else:
        for log in state.logs[-25:]:  # Show last 25 messages
            # Parse and format log
            if "SENTRY" in log:
                msg_class = "msg-sentry"
                icon = "👁️"
            elif "ANALYST" in log:
                msg_class = "msg-analyst"
                icon = "🧠"
            elif "GUARDRAIL" in log or "Guardrail" in log:
                msg_class = "msg-guardrail"
                icon = "🛡️"
            elif "EXECUTOR" in log:
                msg_class = "msg-executor"
                icon = "⚡"
            elif "FAST-TRACK" in log or "🚨" in log:
                msg_class = "msg-fasttrack"
                icon = "🚀"
                stream_content += f'<div class="{msg_class}">{icon} {log}</div>'
                continue
            else:
                msg_class = "msg-sentry"
                icon = "📋"
            
            stream_content += f'<div class="{msg_class}">{icon} {log}</div>'
    
    st.markdown(f"""
    <div class="ai-stream">
        {stream_content}
    </div>
    """, unsafe_allow_html=True)


def render_fast_track_banner():
    """Render fast-track activation banner."""
    state = st.session_state.guardian_state
    
    if state.fast_track_triggered:
        st.markdown("""
        <div class="fast-track-banner">
            🚨 FAST-TRACK EMERGENCY RESPONSE ACTIVATED 🚨
            <br/>
            AI Analyst & Guardrail bypassed for immediate execution
        </div>
        """, unsafe_allow_html=True)


def render_crash_simulator():
    """Render manual crash simulator with slider."""
    st.markdown("### 🔥 Manual Crash Simulator")
    st.markdown("*Drag the slider to simulate a market crash*")
    
    state = st.session_state.guardian_state
    
    if not state.price_history:
        st.warning("⚠️ Waiting for initial price data...")
        return
    
    current_price = state.price_history[-1]
    
    # Crash percentage slider
    crash_pct = st.slider(
        "Crash Percentage",
        min_value=0,
        max_value=20,
        value=0,
        step=1,
        format="-%d%%",
        help="Simulate a market crash by percentage"
    )
    
    if crash_pct > 0:
        crashed_price = current_price * (1 - crash_pct/100)
        st.info(f"📉 Simulated price: ${crashed_price:,.2f} (-{crash_pct}%)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🚨 TRIGGER CRASH", use_container_width=True, type="primary", disabled=(crash_pct == 0)):
            trigger_manual_crash(crash_pct)
    
    with col2:
        if st.button("🔄 Reset System", use_container_width=True):
            reset_system()


def render_execution_history():
    """Render execution history with Plasma explorer links."""
    st.markdown("### 📋 Execution History")
    
    history = st.session_state.execution_history
    
    if not history:
        st.info("ℹ️ No emergency executions yet")
    else:
        for idx, record in enumerate(reversed(history[-5:])):
            with st.expander(f"📝 Execution #{len(history) - idx}: {record['trigger']}", expanded=(idx==0)):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**Time:** {record['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if isinstance(record['timestamp'], datetime) else record['timestamp']}")
                    st.markdown(f"**BTC Price:** {record['btc_price']}")
                    st.markdown(f"**Risk Score:** {record['risk_score']}/100")
                
                with col2:
                    st.markdown(f"**Fast-Track:** {record['fast_track']}")
                    st.markdown(f"**Status:** {record['status']}")
                
                # Plasma explorer link
                tx_hash = record['tx_hash']
                plasma_url = f"https://plasma.blockscout.com/tx/{tx_hash}"
                
                st.markdown(f"""
                <a href="{plasma_url}" target="_blank" class="plasma-link">
                    🔍 View on Plasma Explorer: {tx_hash[:10]}...{tx_hash[-8:]}
                </a>
                """, unsafe_allow_html=True)


def render_fast_track_overlay():
    """Render fullscreen fast-track alert overlay."""
    state = st.session_state.guardian_state
    
    if state.fast_track_triggered and not st.session_state.get('overlay_dismissed', False):
        st.markdown("""
        <div class="fullscreen-alert" onclick="this.style.display='none'">
            <h1>🚀 FAST-TRACK</h1>
            <h2 style="color: white; font-size: 48px;">EMERGENCY RESPONSE ACTIVATED</h2>
            <p style="color: white; font-size: 24px; margin-top: 30px;">Click anywhere to dismiss</p>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# ACTIONS
# ============================================================================

def trigger_manual_crash(crash_pct: int):
    """Trigger a manual crash simulation."""
    state = st.session_state.guardian_state
    
    if not state.price_history:
        st.error("No price data available.")
        return
    
    current_price = state.price_history[-1]
    crashed_price = current_price * (1 - crash_pct/100)
    
    # Add crashed price to history
    state.price_history.append(crashed_price)
    
    # Check if fast-track should trigger (>5% instant drop)
    if crash_pct >= 5:
        state.fast_track_triggered = True
        state.decision = "EXIT"
        state.current_risk_score = 100
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        state.logs.append(
            f"[{timestamp}] 🚨 CRASH DETECTED! "
            f"Price drop: -{crash_pct}% (${current_price:,.2f} → ${crashed_price:,.2f})"
        )
        state.logs.append(f"[{timestamp}] 🚀 [FAST-TRACK] Instant crash >5%, bypassing AI Analyst & Guardrail")
        state.logs.append(f"[{timestamp}] ⚡ [EXECUTOR] Emergency transfer initiated to safe wallet")
        
        # Record execution
        execution_record = {
            "timestamp": datetime.now(),
            "trigger": f"{crash_pct}% Manual Crash",
            "btc_price": f"${crashed_price:,.2f}",
            "risk_score": 100,
            "fast_track": "Yes",
            "tx_hash": f"0xFAST_{int(time.time())}{crash_pct}",
            "status": "Executed (0 Gas)"
        }
        st.session_state.execution_history.append(execution_record)
    else:
        # Gradual decline - goes through AI
        state.current_risk_score = min(crash_pct * 4, 75)
        state.decision = "MONITOR" if crash_pct < 3 else "EXIT"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        state.logs.append(f"[{timestamp}] 👁️ [SENTRY] Price change detected: -{crash_pct}%")
        state.logs.append(f"[{timestamp}] 🧠 [ANALYST] Analyzing market trend...")
        state.logs.append(f"[{timestamp}] 🧠 [ANALYST] Risk level: {state.current_risk_score}/100, Decision: {state.decision}")
        
        if state.decision == "EXIT":
            state.logs.append(f"[{timestamp}] 🛡️ [GUARDRAIL] Validating exit conditions...")
            state.logs.append(f"[{timestamp}] 🛡️ [GUARDRAIL] Exit approved - executing transfer")
            state.logs.append(f"[{timestamp}] ⚡ [EXECUTOR] Emergency transfer completed")
            
            execution_record = {
                "timestamp": datetime.now(),
                "trigger": f"{crash_pct}% Manual Crash",
                "btc_price": f"${crashed_price:,.2f}",
                "risk_score": state.current_risk_score,
                "fast_track": "No",
                "tx_hash": f"0xNORM_{int(time.time())}{crash_pct}",
                "status": "Executed (0 Gas)"
            }
            st.session_state.execution_history.append(execution_record)
    
    st.session_state.guardian_state = state
    st.session_state.crash_simulated = True
    
    if state.fast_track_triggered:
        st.success(f"🚀 FAST-TRACK ACTIVATED! {crash_pct}% crash triggered immediate response")
    else:
        st.info(f"📊 {crash_pct}% decline processed through AI analysis")
    
    time.sleep(0.5)
    st.rerun()


def reset_system():
    """Reset the guardian system."""
    st.session_state.guardian_state = GuardianState()
    st.session_state.crash_simulated = False
    st.success("✅ System reset complete")
    time.sleep(0.5)
    st.rerun()


def run_monitoring_cycle():
    """Run one monitoring cycle."""
    if not st.session_state.oracle_connected:
        return
    
    try:
        swarm = st.session_state.swarm
        state = st.session_state.guardian_state
        
        # Run swarm cycle
        new_state = swarm.run_cycle(state)
        
        # Update session state
        st.session_state.guardian_state = new_state
        
        # Check for new executions
        if new_state.emergency_transfer_tx and not any(
            h.get("tx_hash") == new_state.emergency_transfer_tx 
            for h in st.session_state.execution_history
        ):
            execution_record = {
                "timestamp": datetime.now(),
                "trigger": "Market Condition",
                "btc_price": f"${new_state.price_history[-1]:,.2f}" if new_state.price_history else "N/A",
                "risk_score": new_state.current_risk_score,
                "fast_track": "Yes" if new_state.fast_track_triggered else "No",
                "tx_hash": new_state.emergency_transfer_tx,
                "status": "Executed"
            }
            st.session_state.execution_history.append(execution_record)
    
    except Exception as e:
        st.error(f"Monitoring cycle error: {e}")


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    """Main application entry point."""
    # Initialize
    init_session_state()
    apply_custom_css()
    
    # Render header
    render_header()
    
    # Connection status
    if not st.session_state.oracle_connected:
        st.error(f"⚠️ Failed to connect to Flare network: {st.session_state.get('connection_error', 'Unknown error')}")
        st.info("💡 Set GEMINI_API_KEY and optionally PLASMA_PRIVATE_KEY environment variables for full functionality")
        return
    
    # Run monitoring cycle
    if st.session_state.auto_refresh and not st.session_state.crash_simulated:
        run_monitoring_cycle()
    
    # Fast-track overlay
    render_fast_track_overlay()
    
    # Main layout - Giant price display
    render_giant_price_display()
    
    st.markdown("---")
    
    # Risk gauge and controls
    col1, col2 = st.columns([1, 1])
    
    with col1:
        render_risk_gauge()
    
    with col2:
        render_crash_simulator()
    
    st.markdown("---")
    
    # AI Thinking Stream
    render_ai_thinking_stream()
    
    st.markdown("---")
    
    # Execution History
    render_execution_history()
    
    # Auto-refresh toggle in sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Settings")
        auto_refresh = st.checkbox("Auto Refresh", value=st.session_state.auto_refresh)
        st.session_state.auto_refresh = auto_refresh
        
        if st.session_state.guardian_state.fast_track_triggered:
            if st.button("❌ Dismiss Alert"):
                st.session_state.overlay_dismissed = True
                st.rerun()
    
    # Auto-refresh
    if st.session_state.auto_refresh:
        time.sleep(2)
        st.rerun()


if __name__ == "__main__":
    main()
