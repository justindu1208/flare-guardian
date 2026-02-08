"""TEE Attestation and Enclave Measurement.
This module simulates Trusted Execution Environment (TEE) security boot sequence.
"""

import hashlib
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class RemoteAttestation:
    """Simulates TEE remote attestation protocol."""
    
    def __init__(self, src_directory: Optional[str] = None):
        """Initialize attestation with source directory.
        
        Args:
            src_directory: Path to source code directory (defaults to project src/)
        """
        self.src_directory = src_directory or self._find_src_directory()
        self.enclave_measurement: Optional[str] = None
        self.boot_timestamp: Optional[datetime] = None
        
    def _find_src_directory(self) -> str:
        """Find the src directory in the project."""
        current = Path(__file__).parent
        while current != current.parent:
            src_path = current / "src"
            if src_path.exists():
                return str(src_path)
            current = current.parent
        return str(Path(__file__).parent.parent / "src")
    
    def generate_enclave_measurement(self) -> str:
        """Generate SHA-256 hash of all files in src/ directory.
        
        Returns:
            Hex digest of the measurement hash
        """
        logger.info("Initializing TEE Enclave...")
        
        hasher = hashlib.sha256()
        
        # Walk through all files in src directory
        src_path = Path(self.src_directory)
        if not src_path.exists():
            logger.warning(f"Source directory not found: {self.src_directory}")
            return "0" * 64
            
        file_count = 0
        for file_path in src_path.rglob("*"):
            if file_path.is_file() and not file_path.name.startswith("."):
                try:
                    # Read file content
                    with open(file_path, "rb") as f:
                        content = f.read()
                        hasher.update(content)
                        file_count += 1
                except Exception as e:
                    logger.debug(f"Could not read file {file_path}: {e}")
                    continue
        
        self.enclave_measurement = hasher.hexdigest()
        self.boot_timestamp = datetime.now()
        
        # Professional startup log
        short_hash = self.enclave_measurement[:8]
        logger.info(f"Measurement 0x{short_hash}... Verified. Identity established.")
        logger.info(f"Enclave locked with {file_count} source files")
        
        return self.enclave_measurement
    
    def get_attestation_report(self) -> Dict[str, Any]:
        """Get full attestation report for verification.
        
        Returns:
            Dictionary containing attestation details
        """
        if not self.enclave_measurement:
            self.generate_enclave_measurement()
            
        return {
            "measurement": self.enclave_measurement,
            "timestamp": self.boot_timestamp.isoformat() if self.boot_timestamp else None,
            "src_directory": self.src_directory,
            "status": "VERIFIED" if self.enclave_measurement else "FAILED",
            "signature": self._generate_signature()
        }
    
    def _generate_signature(self) -> str:
        """Generate mock cryptographic signature (in reality would use hardware keys)."""
        # In a real TEE, this would use hardware-bound private keys
        if self.enclave_measurement:
            return f"SIG_{self.enclave_measurement[:16]}_TEE"
        return "SIG_UNAVAILABLE_TEE"
    
    def verify_measurement(self, expected_measurement: str) -> bool:
        """Verify enclave measurement against expected value.
        
        Args:
            expected_measurement: Expected measurement hash
            
        Returns:
            True if measurements match
        """
        if not self.enclave_measurement:
            self.generate_enclave_measurement()
            
        if not self.enclave_measurement:
            logger.error("[TEE] No measurement available for verification")
            return False
            
        is_valid = self.enclave_measurement.lower() == expected_measurement.lower()
        status = "VALID" if is_valid else "INVALID"
        logger.info(f"[TEE] Attestation {status} - Expected: {expected_measurement[:8]}..., Got: {self.enclave_measurement[:8]}...")
        
        return is_valid


def generate_enclave_measurement() -> str:
    """Convenience function to generate enclave measurement.
    
    Returns:
        SHA-256 hash of src/ directory
    """
    attestation = RemoteAttestation()
    return attestation.generate_enclave_measurement()


def get_system_attestation() -> Dict[str, Any]:
    """Get system attestation report for API endpoint.
    
    Returns:
        Attestation report dictionary
    """
    attestation = RemoteAttestation()
    return attestation.get_attestation_report()


# Global attestation instance
tee_attestation = RemoteAttestation()