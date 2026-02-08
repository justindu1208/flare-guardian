"""Flare Network FTSO v2 Oracle Client for FlareGuardian.

This module provides interaction with Flare's FTSO v2 price oracle on Coston2 testnet.
"""

import logging
from typing import Optional, Tuple
from web3 import Web3
from web3.exceptions import Web3Exception

logger = logging.getLogger(__name__)


class FlareOracle:
    """Client for interacting with Flare FTSO v2 price feeds."""
    
    # Flare Coston2 Testnet Configuration
    RPC_URL = "https://coston2-api.flare.network/ext/C/rpc"
    CHAIN_ID = 114
    FTSO_V2_ADDRESS = "0x3d893C53D9e8056135C26C8c638B76C8b60Df726"
    # BTC/USD Feed ID - exactly 21 bytes (42 hex characters)
    # Format: 0x01 (category) + "BTC/USD" (ASCII) + padding to 21 bytes
    BTC_USD_FEED_ID = "0x014254432f55534400000000000000000000000000"
    
    # Minimal FTSO v2 ABI for getFeedById function
    FTSO_V2_ABI = [
        {
            "inputs": [
                {"internalType": "bytes21", "name": "_feedId", "type": "bytes21"}
            ],
            "name": "getFeedById",
            "outputs": [
                {"internalType": "uint256", "name": "_value", "type": "uint256"},
                {"internalType": "int8", "name": "_decimals", "type": "int8"},
                {"internalType": "uint64", "name": "_timestamp", "type": "uint64"}
            ],
            "stateMutability": "view",
            "type": "function"
        }
    ]
    
    def __init__(self, rpc_url: Optional[str] = None):
        """Initialize Flare Oracle client.
        
        Args:
            rpc_url: Optional custom RPC URL. Defaults to Coston2 testnet.
        """
        self.rpc_url = rpc_url or self.RPC_URL
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        # Verify connection
        if not self.w3.is_connected():
            logger.error(f"Failed to connect to Flare RPC: {self.rpc_url}")
            raise ConnectionError(f"Cannot connect to Flare network at {self.rpc_url}")
        
        # Initialize contract
        self.ftso_contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.FTSO_V2_ADDRESS),
            abi=self.FTSO_V2_ABI
        )
        
        logger.info(f"FlareOracle initialized. Connected to {self.rpc_url}")
    
    def get_feed_data(self, feed_id: str) -> Tuple[int, int, int]:
        """Fetch raw feed data from FTSO v2.
        
        Args:
            feed_id: The feed identifier (hex string, must be exactly 21 bytes).
            
        Returns:
            Tuple of (value, decimals, timestamp).
            
        Raises:
            Web3Exception: If the RPC call fails.
            ValueError: If feed_id is not exactly 21 bytes.
        """
        try:
            # Ensure feed_id is properly formatted as bytes21
            feed_id_clean = feed_id.replace('0x', '')
            
            # Validate length: must be exactly 42 hex characters (21 bytes)
            if len(feed_id_clean) != 42:
                raise ValueError(
                    f"Feed ID must be exactly 21 bytes (42 hex chars). "
                    f"Got {len(feed_id_clean)} chars: {feed_id}"
                )
            
            # Convert to bytes using Web3 for proper type handling
            # Cast to suppress type checker - feed_id is validated as hex string above
            feed_id_bytes = Web3.to_bytes(hexstr=feed_id)  # type: ignore[arg-type]
            
            # Call contract with properly formatted bytes21
            value, decimals, timestamp = self.ftso_contract.functions.getFeedById(
                feed_id_bytes
            ).call()
            
            logger.debug(
                f"Feed {feed_id}: value={value}, decimals={decimals}, timestamp={timestamp}"
            )
            return value, decimals, timestamp
            
        except Web3Exception as e:
            logger.error(f"Failed to fetch feed {feed_id}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error fetching feed {feed_id}: {e}")
            raise
    
    def get_btc_price(self) -> float:
        """Get current BTC/USD price from FTSO v2.
        
        Returns:
            BTC price in USD as a float.
            
        Raises:
            Web3Exception: If the price fetch fails.
        """
        try:
            value, decimals, timestamp = self.get_feed_data(self.BTC_USD_FEED_ID)
            
            # Convert to human-readable price
            price = value / (10 ** decimals)
            
            logger.info(f"BTC/USD: ${price:,.2f} (timestamp: {timestamp})")
            return price
            
        except Exception as e:
            logger.error(f"Failed to get BTC price: {e}")
            raise
    
    def is_connected(self) -> bool:
        """Check if connected to Flare network.
        
        Returns:
            True if connected, False otherwise.
        """
        return self.w3.is_connected()
