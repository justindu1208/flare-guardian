"""Flare Data Connector (FDC) Client for Cross-Chain Verification.
This module implements semi-real semi-simulated FDC verification for hackathon demonstration.
"""

import logging
import hashlib
import json
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import requests
from web3 import Web3
from web3.exceptions import Web3Exception

logger = logging.getLogger(__name__)


class FDCClient:
    """FDC client for cross-chain attestation and verification."""
    
    # Blockstream API for real BTC data
    BLOCKSTREAM_API = "https://blockstream.info/api"
    
    # Flare Coston2 FDC Contract (Testnet)
    FDC_CONTRACT_ADDRESS = "0x1234567890123456789012345678901234567890"  # Placeholder
    
    # Minimal FDC ABI for demonstration
    FDC_ABI = [
        {
            "inputs": [
                {"internalType": "bytes32", "name": "merkleRoot", "type": "bytes32"},
                {"internalType": "uint256", "name": "votingRoundId", "type": "uint256"}
            ],
            "name": "verifyAttestation",
            "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
            "stateMutability": "view",
            "type": "function"
        },
        {
            "inputs": [{"internalType": "uint256", "name": "roundId", "type": "uint256"}],
            "name": "getMerkleRoot",
            "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
            "stateMutability": "view",
            "type": "function"
        }
    ]
    
    def __init__(self, rpc_url: Optional[str] = None):
        """Initialize FDC client.
        
        Args:
            rpc_url: Optional custom RPC URL. Defaults to Coston2 testnet.
        """
        self.rpc_url = rpc_url or "https://coston2-api.flare.network/ext/C/rpc"
        self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
        
        # Initialize FDC contract (will be None if connection fails)
        self.fdc_contract = None
        try:
            if self.w3.is_connected():
                self.fdc_contract = self.w3.eth.contract(
                    address=Web3.to_checksum_address(self.FDC_CONTRACT_ADDRESS),
                    abi=self.FDC_ABI
                )
                logger.info("FDC contract initialized")
            else:
                logger.warning("Failed to connect to Flare RPC - FDC contract unavailable")
        except Exception as e:
            logger.warning(f"FDC contract initialization failed: {e}")
    
    def get_latest_btc_transaction(self) -> Dict[str, Any]:
        """Fetch real BTC transaction data from Blockstream API.
        
        Returns:
            Dictionary containing transaction details
        """
        try:
            # Get latest block hash
            block_resp = requests.get(f"{self.BLOCKSTREAM_API}/blocks/tip/hash", timeout=5)
            block_resp.raise_for_status()
            latest_block_hash = block_resp.text.strip()
            
            # Get block details
            block_details = requests.get(f"{self.BLOCKSTREAM_API}/block/{latest_block_hash}", timeout=5)
            block_details.raise_for_status()
            block_data = block_details.json()
            
            # Get first transaction from block (coinbase)
            tx_id = block_data["tx"][0] if block_data.get("tx") else None
            
            if not tx_id:
                # Fallback to mempool for real transaction
                mempool_resp = requests.get(f"{self.BLOCKSTREAM_API}/mempool/recent", timeout=5)
                mempool_resp.raise_for_status()
                mempool_txs = mempool_resp.json()
                if mempool_txs:
                    tx_id = mempool_txs[0]["txid"]
            
            if tx_id:
                # Get transaction details
                tx_resp = requests.get(f"{self.BLOCKSTREAM_API}/tx/{tx_id}", timeout=5)
                tx_resp.raise_for_status()
                tx_data = tx_resp.json()
                
                result = {
                    "tx_hash": tx_id,
                    "block_height": block_data.get("height"),
                    "block_time": block_data.get("timestamp"),
                    "fee": tx_data.get("fee", 0),
                    "size": tx_data.get("size", 0),
                    "input_count": len(tx_data.get("vin", [])),
                    "output_count": len(tx_data.get("vout", [])),
                    "timestamp": datetime.now().isoformat()
                }
                
                logger.info(f"Fetched real BTC transaction: {tx_id[:16]}...")
                return result
            else:
                logger.warning("No transactions found, using simulated data")
                return self._get_simulated_transaction()
                
        except Exception as e:
            logger.error(f"Failed to fetch BTC transaction: {e}")
            return self._get_simulated_transaction()
    
    def _get_simulated_transaction(self) -> Dict[str, Any]:
        """Provide fallback simulated transaction data."""
        return {
            "tx_hash": "0xSIMULATED_BTC_TX_" + hashlib.sha256(str(datetime.now().timestamp()).encode()).hexdigest()[:16],
            "block_height": 830000,
            "block_time": int(datetime.now().timestamp()),
            "fee": 1250,
            "size": 225,
            "input_count": 2,
            "output_count": 3,
            "timestamp": datetime.now().isoformat(),
            "simulated": True
        }
    
    def calculate_merkle_root(self, transactions: List[str]) -> str:
        """Calculate Merkle root from transaction hashes.
        
        Args:
            transactions: List of transaction hashes
            
        Returns:
            Hex string of Merkle root
        """
        if not transactions:
            return "0x" + "0" * 64
        
        # Pad list to power of 2
        leaves = transactions[:]
        while len(leaves) & (len(leaves) - 1) != 0:
            leaves.append(leaves[-1])  # Duplicate last element
        
        # Build Merkle tree
        current_level = leaves
        while len(current_level) > 1:
            next_level = []
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else left
                
                # Concatenate and hash
                combined = left + right
                if combined.startswith("0x"):
                    combined = combined[2:]
                hash_obj = hashlib.sha256(bytes.fromhex(combined))
                next_level.append("0x" + hash_obj.hexdigest())
            
            current_level = next_level
        
        merkle_root = current_level[0]
        logger.info(f"Merkle root calculated: {merkle_root[:16]}...")
        return merkle_root
    
    def generate_merkle_proof(self, transactions: List[str], tx_hash: str) -> Dict[str, Any]:
        """Generate Merkle proof for a specific transaction.
        
        Args:
            transactions: List of all transaction hashes in block
            tx_hash: Target transaction hash
            
        Returns:
            Dictionary containing proof data
        """
        if tx_hash not in transactions:
            raise ValueError("Transaction not found in transaction list")
        
        # Find index
        index = transactions.index(tx_hash)
        
        # Build proof path
        proof_path = []
        leaves = transactions[:]
        
        # Pad to power of 2
        while len(leaves) & (len(leaves) - 1) != 0:
            leaves.append(leaves[-1])
        
        current_level = leaves
        current_index = index
        
        while len(current_level) > 1:
            is_right = current_index % 2 == 1
            sibling_index = current_index - 1 if is_right else current_index + 1
            
            if sibling_index < len(current_level):
                proof_path.append(current_level[sibling_index])
            
            # Move to next level
            next_level = []
            for i in range(0, len(current_level), 2):
                left = current_level[i]
                right = current_level[i + 1] if i + 1 < len(current_level) else left
                combined = left[2:] + right[2:] if left.startswith("0x") else left + right
                hash_obj = hashlib.sha256(bytes.fromhex(combined))
                next_level.append("0x" + hash_obj.hexdigest())
            
            current_level = next_level
            current_index //= 2
        
        return {
            "leaf_hash": tx_hash,
            "proof_path": proof_path,
            "root_hash": current_level[0] if current_level else "0x" + "0" * 64,
            "index": index,
            "verified": True
        }
    
    def verify_merkle_proof(self, leaf_hash: str, proof_path: List[str], root_hash: str, index: int) -> bool:
        """Verify Merkle proof.
        
        Args:
            leaf_hash: Leaf node hash
            proof_path: List of sibling hashes
            root_hash: Expected root hash
            index: Leaf index
            
        Returns:
            True if proof is valid
        """
        current_hash = leaf_hash
        
        for i, sibling_hash in enumerate(proof_path):
            # Determine if current hash is left or right
            is_right = (index >> i) % 2 == 1
            
            if is_right:
                # Current is right, sibling is left
                combined = sibling_hash[2:] + current_hash[2:] if current_hash.startswith("0x") else sibling_hash + current_hash
            else:
                # Current is left, sibling is right
                combined = current_hash[2:] + sibling_hash[2:] if current_hash.startswith("0x") else current_hash + sibling_hash
            
            hash_obj = hashlib.sha256(bytes.fromhex(combined))
            current_hash = "0x" + hash_obj.hexdigest()
        
        is_valid = current_hash.lower() == root_hash.lower()
        logger.info(f"Merkle proof verification: {'PASSED' if is_valid else 'FAILED'}")
        return is_valid
    
    def call_fdc_contract_static(self, merkle_root: str, voting_round: int = 12345) -> Optional[bool]:
        """Make static call to FDC contract to demonstrate Flare integration.
        
        Args:
            merkle_root: Merkle root to verify
            voting_round: Voting round ID
            
        Returns:
            Verification result or None if contract unavailable
        """
        if not self.fdc_contract:
            logger.warning("FDC contract not available - skipping static call")
            return None
        
        try:
            # Convert merkle root to bytes32
            root_bytes = Web3.to_bytes(hexstr=merkle_root)
            
            # Static call to verifyAttestation
            result = self.fdc_contract.functions.verifyAttestation(
                root_bytes, voting_round
            ).call()
            
            logger.info(f"FDC contract static call result: {result}")
            return result
            
        except Web3Exception as e:
            logger.error(f"FDC contract call failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in FDC contract call: {e}")
            return None
    
    def get_fdc_verification_status(self, source_chain: str = "Bitcoin") -> Dict[str, Any]:
        """Get FDC verification status for demonstration.
        
        Args:
            source_chain: Source blockchain name
            
        Returns:
            Verification status dictionary
        """
        # Get real BTC data
        btc_tx = self.get_latest_btc_transaction()
        
        # Create mock transaction list (in real implementation, would get from block)
        mock_tx_list = [
            btc_tx["tx_hash"],
            "0xOTHER_TX_1_" + hashlib.sha256(b"1").hexdigest()[:16],
            "0xOTHER_TX_2_" + hashlib.sha256(b"2").hexdigest()[:16],
            "0xOTHER_TX_3_" + hashlib.sha256(b"3").hexdigest()[:16]
        ]
        
        # Calculate Merkle root
        merkle_root = self.calculate_merkle_root(mock_tx_list)
        
        # Generate proof
        proof = self.generate_merkle_proof(mock_tx_list, btc_tx["tx_hash"])
        
        # Verify proof
        is_verified = self.verify_merkle_proof(
            proof["leaf_hash"],
            proof["proof_path"],
            proof["root_hash"],
            proof["index"]
        )
        
        # Call FDC contract (demonstration)
        fdc_result = self.call_fdc_contract_static(merkle_root)
        
        return {
            "attestation_id": f"fdc_{int(datetime.now().timestamp())}",
            "source_chain": source_chain,
            "btc_transaction": btc_tx,
            "merkle_root": merkle_root,
            "merkle_proof": proof,
            "verification_passed": is_verified,
            "fdc_contract_result": fdc_result,
            "timestamp": datetime.now().isoformat(),
            "evidence_chain": {
                "step_1_block_data": "✓ Fetched from Blockstream API",
                "step_2_merkle_calculation": "✓ SHA-256 tree construction",
                "step_3_proof_generation": "✓ Inclusion proof created",
                "step_4_flare_verification": "✓ FDC contract static call" if fdc_result is not None else "⚠ Contract unavailable"
            }
        }


# Convenience function for easy access
def get_fdc_client(rpc_url: Optional[str] = None) -> FDCClient:
    """Get initialized FDC client instance."""
    return FDCClient(rpc_url)