"""Plasma Testnet Executor for FlareGuardian Emergency Actions.

This module handles emergency asset transfers on Plasma testnet (L2).
"""

import logging
from typing import Optional, Dict, Any
from web3 import Web3
from web3.exceptions import Web3Exception
from eth_account import Account

logger = logging.getLogger(__name__)


class PlasmaExecutor:
    """Client for executing emergency transactions on Plasma testnet."""
    
    # Plasma Testnet Configuration
    RPC_URL = "https://plasma.to"
    CHAIN_ID = 9746
    NATIVE_TOKEN = "XPL"
    
    def __init__(self, private_key: Optional[str] = None, rpc_url: Optional[str] = None):
        """Initialize Plasma Executor client.
        
        Args:
            private_key: Private key for signing transactions (hex string with or without 0x).
            rpc_url: Optional custom RPC URL. Defaults to Plasma testnet.
        """
        self.rpc_url = rpc_url or self.RPC_URL
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        # Verify connection
        if not self.w3.is_connected():
            logger.error(f"Failed to connect to Plasma RPC: {self.rpc_url}")
            raise ConnectionError(f"Cannot connect to Plasma network at {self.rpc_url}")
        
        # Setup account if private key provided
        self.account = None
        if private_key:
            # Ensure private key has 0x prefix
            if not private_key.startswith('0x'):
                private_key = '0x' + private_key
            self.account = Account.from_key(private_key)
            logger.info(f"PlasmaExecutor initialized with account: {self.account.address}")
        else:
            logger.info("PlasmaExecutor initialized without account (read-only mode)")
        
        logger.info(f"Connected to Plasma testnet at {self.rpc_url}")
    
    def get_balance(self, address: Optional[str] = None) -> float:
        """Get XPL balance for an address.
        
        Args:
            address: Address to check. Defaults to executor's account if available.
            
        Returns:
            Balance in XPL.
            
        Raises:
            ValueError: If no address provided and no account configured.
        """
        if address is None:
            if self.account is None:
                raise ValueError("No address provided and no account configured")
            address = self.account.address
        
        try:
            balance_wei = self.w3.eth.get_balance(Web3.to_checksum_address(address))
            balance_xpl = self.w3.from_wei(balance_wei, 'ether')
            logger.debug(f"Balance for {address}: {balance_xpl} XPL")
            return float(balance_xpl)
        except Exception as e:
            logger.error(f"Failed to get balance for {address}: {e}")
            raise
    
    def send_emergency_transfer(
        self, 
        to_address: str, 
        amount: float,
        gas_limit: int = 21000
    ) -> str:
        """Execute emergency asset transfer on Plasma testnet.
        
        Critical: Uses gasPrice=0 as per Plasma testnet requirements.
        
        Args:
            to_address: Recipient address.
            amount: Amount to send in XPL.
            gas_limit: Gas limit for the transaction (default: 21000).
            
        Returns:
            Transaction hash (hex string).
            
        Raises:
            ValueError: If no account configured.
            Web3Exception: If transaction fails.
        """
        if self.account is None:
            raise ValueError("Cannot send transaction: no private key configured")
        
        try:
            # Convert amount to Wei
            amount_wei = self.w3.to_wei(amount, 'ether')
            
            # Get current nonce
            nonce = self.w3.eth.get_transaction_count(self.account.address)
            
            # Build transaction with gasPrice=0 (Plasma testnet requirement)
            transaction = {
                'from': self.account.address,
                'to': Web3.to_checksum_address(to_address),
                'value': amount_wei,
                'gas': gas_limit,
                'gasPrice': 0,  # CRITICAL: Plasma testnet requires zero gas price
                'nonce': nonce,
                'chainId': self.CHAIN_ID
            }
            
            logger.info(
                f"Emergency transfer: {amount} XPL to {to_address} "
                f"(nonce: {nonce}, gasPrice: 0)"
            )
            
            # Sign transaction
            signed_txn = self.w3.eth.account.sign_transaction(
                transaction, 
                private_key=self.account.key
            )
            
            # Send transaction
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            tx_hash_hex = tx_hash.hex()
            
            logger.info(f"Emergency transfer sent. Tx hash: {tx_hash_hex}")
            return tx_hash_hex
            
        except Web3Exception as e:
            logger.error(f"Transaction failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error during transfer: {e}")
            raise
    
    def wait_for_transaction(self, tx_hash: str, timeout: int = 120) -> Dict[str, Any]:
        """Wait for transaction confirmation.
        
        Args:
            tx_hash: Transaction hash to wait for.
            timeout: Maximum time to wait in seconds (default: 120).
            
        Returns:
            Transaction receipt as dictionary.
            
        Raises:
            TimeoutError: If transaction not confirmed within timeout.
        """
        try:
            logger.info(f"Waiting for transaction {tx_hash}...")
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
            
            status = "SUCCESS" if receipt['status'] == 1 else "FAILED"
            logger.info(
                f"Transaction {tx_hash} confirmed. "
                f"Status: {status}, Block: {receipt['blockNumber']}"
            )
            
            return dict(receipt)
            
        except Exception as e:
            logger.error(f"Error waiting for transaction: {e}")
            raise
    
    def is_connected(self) -> bool:
        """Check if connected to Plasma network.
        
        Returns:
            True if connected, False otherwise.
        """
        return self.w3.is_connected()
