"""Demo configuration for performance modes.
This module defines different performance profiles for the FlareGuardian dashboard.
"""

from enum import Enum
from typing import Dict, Any


class PerformanceMode(Enum):
    """Performance modes for the dashboard."""
    RELIABILITY = "reliability"  # 60s updates - maximum stability
    BALANCED = "balanced"       # 10s updates - good performance/stability balance
    PITCH = "pitch"            # 3s updates - maximum responsiveness


class DemoConfig:
    """Configuration manager for demo performance modes."""
    
    def __init__(self):
        """Initialize with default balanced mode."""
        self.current_mode = PerformanceMode.BALANCED
        self._mode_configs = self._build_mode_configs()
    
    def _build_mode_configs(self) -> Dict[PerformanceMode, Dict[str, Any]]:
        """Build configuration for each performance mode."""
        return {
            PerformanceMode.RELIABILITY: {
                # Maximum stability settings
                "update_interval": 60.0,  # seconds
                "websocket_broadcast_interval": 60.0,
                "chart_animation_enabled": False,
                "portfolio_ticker_animation": False,
                "ui_glow_effects": False,
                "scanline_effect": False,
                "data_stream_effect": False,
                "terminal_cursor_blink": False,
                "agent_card_pulse": False,
                "price_pulse_effect": False,
                "glitch_effect_intensity": 0.0,
                "render_quality": "low",  # Disable expensive SVG effects
                "max_chart_points": 30,   # Reduce data points
                "log_buffer_size": 50,    # Reduce memory usage
            },
            PerformanceMode.BALANCED: {
                # Balanced performance and features
                "update_interval": 10.0,
                "websocket_broadcast_interval": 10.0,
                "chart_animation_enabled": True,
                "portfolio_ticker_animation": True,
                "ui_glow_effects": True,
                "scanline_effect": True,
                "data_stream_effect": True,
                "terminal_cursor_blink": True,
                "agent_card_pulse": True,
                "price_pulse_effect": True,
                "glitch_effect_intensity": 0.5,
                "render_quality": "medium",
                "max_chart_points": 50,
                "log_buffer_size": 100,
            },
            PerformanceMode.PITCH: {
                # Maximum responsiveness
                "update_interval": 3.0,
                "websocket_broadcast_interval": 3.0,
                "chart_animation_enabled": True,
                "portfolio_ticker_animation": True,
                "ui_glow_effects": True,
                "scanline_effect": True,
                "data_stream_effect": True,
                "terminal_cursor_blink": True,
                "agent_card_pulse": True,
                "price_pulse_effect": True,
                "glitch_effect_intensity": 1.0,
                "render_quality": "high",
                "max_chart_points": 100,
                "log_buffer_size": 200,
            }
        }
    
    def set_mode(self, mode: PerformanceMode) -> None:
        """Set the current performance mode."""
        self.current_mode = mode
    
    def get_current_config(self) -> Dict[str, Any]:
        """Get configuration for current mode."""
        return self._mode_configs[self.current_mode].copy()
    
    def get_mode_config(self, mode: PerformanceMode) -> Dict[str, Any]:
        """Get configuration for specific mode."""
        return self._mode_configs[mode].copy()
    
    def is_reliability_mode(self) -> bool:
        """Check if reliability mode is active."""
        return self.current_mode == PerformanceMode.RELIABILITY
    
    def is_pitch_mode(self) -> bool:
        """Check if pitch mode is active."""
        return self.current_mode == PerformanceMode.PITCH
    
    def get_mode_display_name(self) -> str:
        """Get human-readable mode name."""
        names = {
            PerformanceMode.RELIABILITY: "RELIABILITY",
            PerformanceMode.BALANCED: "BALANCED",
            PerformanceMode.PITCH: "PITCH"
        }
        return names[self.current_mode]
    
    def get_mode_color(self) -> str:
        """Get color code for current mode."""
        colors = {
            PerformanceMode.RELIABILITY: "#00FF41",  # Green - stable
            PerformanceMode.BALANCED: "#00E0FF",     # Cyan - balanced
            PerformanceMode.PITCH: "#FF3366"         # Red - aggressive
        }
        return colors[self.current_mode]


# Global demo configuration instance
demo_config = DemoConfig()


# Convenience functions for frontend integration
def get_frontend_config(mode: str = None) -> Dict[str, Any]:
    """Get frontend-friendly configuration."""
    perf_mode = PerformanceMode(mode) if mode else demo_config.current_mode
    config = demo_config.get_config(perf_mode)
    
    return {
        "mode": perf_mode.value,
        "updateInterval": config["update_interval"],
        "animations": {
            "charts": config["chart_animation"],
            "tickers": config["ticker_animation"],
            "glow": config["glow_effects"],
            "radar": config["radar_scans"],
            "merkle": config["merkle_flashing"],
            "agents": config["agent_pulse"]
        },
        "optimizations": {
            "freezeNonEssential": config["react_memo_freeze"],
            "cpuSaving": config["cpu_optimization"]
        }
    }


def set_performance_mode(mode_str: str):
    """Set performance mode from string."""
    try:
        mode = PerformanceMode(mode_str.lower())
        demo_config.set_mode(mode)
        return True
    except ValueError:
        return False