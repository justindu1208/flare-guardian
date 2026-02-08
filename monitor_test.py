"""FlareGuardian Monitor Test - Verify BTC Price Fetching.

This script tests the FlareOracle "Eyes" by fetching BTC/USD price
from Flare FTSO v2 every 2 seconds.
"""

import time
import logging
import sys
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from flare_guardian.blockchain.flare_client import FlareOracle

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


def main():
    """Run continuous BTC price monitoring test."""
    print("=" * 60)
    print("FlareGuardian Monitor Test")
    print("Fetching BTC/USD from Flare FTSO v2 every 2 seconds")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    
    try:
        # Initialize FlareOracle
        oracle = FlareOracle()
        print(f"✓ Connected to Flare Coston2 testnet")
        print(f"✓ FTSO v2 Address: {oracle.FTSO_V2_ADDRESS}")
        print()
        
        # Continuous monitoring loop
        iteration = 0
        while True:
            iteration += 1
            try:
                # Fetch BTC price
                btc_price = oracle.get_btc_price()
                
                # Display result
                print(f"[{iteration:04d}] BTC/USD: ${btc_price:,.2f}")
                
            except Exception as e:
                logger.error(f"Error fetching price: {e}")
                print(f"[{iteration:04d}] ❌ Error: {e}")
            
            # Wait 2 seconds before next fetch
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n")
        print("=" * 60)
        print("Monitor stopped by user")
        print("=" * 60)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
