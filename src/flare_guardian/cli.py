"""CLI entry point for FlareGuardian.
This module provides command-line interface for running the guardian system.
"""

import argparse

from flare_guardian.api.app import main as api_main


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="FlareGuardian - AI Security Platform")
    parser.add_argument(
        "command",
        choices=["api", "simulate", "reset"],
        help="Command to execute"
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind API server (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind API server (default: 8000)"
    )
    
    args = parser.parse_args()
    
    if args.command == "api":
        # Start API server
        print("🚀 Starting FlareGuardian API Server...")
        print(f"📡 Listening on {args.host}:{args.port}")
        api_main()
    elif args.command == "simulate":
        # Run simulation
        print("🧪 Running simulation...")
        # Would call simulation logic here
    elif args.command == "reset":
        # Reset system
        print("🔄 Resetting system state...")
        # Would call reset logic here


if __name__ == "__main__":
    main()