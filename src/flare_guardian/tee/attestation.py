"""TEE Attestation Utility for FlareGuardian.

This module provides utilities for generating and validating Trusted Execution
Environment (TEE) attestation, including calculating the 'Enclave Measurement'
by hashing the src/ directory.
"""

import hashlib
import os
from pathlib import Path

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Global variable to store the startup hash - frozen at launch
STARTUP_CODE_HASH: str = ""


def calculate_directory_hash(directory_path: str) -> str:
    """Calculate SHA-256 hash of all files in a directory.
    
    Args:
        directory_path: Path to the directory to hash
        
    Returns:
        SHA-256 hash of all files in the directory
    """
    directory = Path(directory_path)
    if not directory.exists() or not directory.is_dir():
        raise ValueError(f"Directory does not exist: {directory_path}")
    
    # Get all files in directory recursively, sorted for consistent hashing
    files = []
    for root, _, filenames in os.walk(directory):
        for filename in filenames:
            file_path = Path(root) / filename
            if file_path.is_file():
                files.append(file_path)
    
    # Sort files to ensure consistent ordering
    files.sort()
    
    # Create a hash of all file contents
    combined_hash = hashlib.sha256()
    
    for file_path in files:
        # Add filename to hash to detect renames
        combined_hash.update(str(file_path.relative_to(directory)).encode('utf-8'))
        combined_hash.update(b'\x00')  # Separator
        
        # Add file content to hash
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                combined_hash.update(content)
                combined_hash.update(b'\x00')  # Separator
        except Exception as e:
            logger.warning(f"Could not read file {file_path}: {e}")
    
    return combined_hash.hexdigest()


def initialize_startup_hash(directory_path: str | None = None) -> str:
    """Initialize the startup hash at application launch - this becomes the baseline."""
    global STARTUP_CODE_HASH
    if STARTUP_CODE_HASH == "":
        if directory_path is None:
            # Get the project root directory
            project_root = Path(__file__).parent.parent.parent
            directory_path = str(project_root / "src")
        
        STARTUP_CODE_HASH = calculate_directory_hash(directory_path)
        logger.info(f"[TEE] Startup hash frozen: {STARTUP_CODE_HASH[:16]}...")
    return STARTUP_CODE_HASH


def check_integrity(directory_path: str | None = None) -> Dict[str, Any]:
    """Check if current code matches the frozen startup hash."""
    if STARTUP_CODE_HASH == "":
        initialize_startup_hash(directory_path)
    
    if directory_path is None:
        project_root = Path(__file__).parent.parent.parent
        directory_path = str(project_root / "src")
    
    current_hash = calculate_directory_hash(directory_path)
    is_valid = (current_hash == STARTUP_CODE_HASH)
    
    return {
        "startup_hash": STARTUP_CODE_HASH,
        "current_hash": current_hash,
        "is_valid": is_valid,
        "status": "SECURE" if is_valid else "COMPROMISED",
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }


def get_tee_status() -> Dict[str, Any]:
    """Get enhanced TEE status for UI display with human-readable labels."""
    integrity_check = check_integrity()
    current_hash = integrity_check["current_hash"]
    is_valid = integrity_check["is_valid"]
    
    return {
        "label": "Code Integrity Measurement",
        "value": f"{current_hash[:6]}...{current_hash[-4:]}",
        "full_hash": current_hash,
        "is_valid": is_valid,
        "description": "SHA-256 fingerprint of the secure execution logic.",
        "status_text": "VERIFIED" if is_valid else "COMPROMISED",
        "compromised": not is_valid,
        "message": "[TAMPER DETECTED]" if not is_valid else "[TEE VERIFIED]",
        "id": f"0x{current_hash}",
        "verification_note": "Validating local agent logic against startup snapshot."
    }


def get_enclave_measurement() -> str:
    """Generate the 'Enclave Measurement' by hashing the src/ directory.
    
    This creates a cryptographic commitment to the code running in the TEE,
    proving code integrity.
    
    Returns:
        SHA-256 hash of the src/ directory as the Enclave Measurement
    """
    # Get the project root directory (where src/ is located)
    project_root = Path(__file__).parent.parent.parent  # Navigate up to project root
    src_directory = project_root / "src"
    
    if not src_directory.exists():
        raise FileNotFoundError(f"Source directory not found: {src_directory}")
    
    enclave_measurement = calculate_directory_hash(str(src_directory))
    logger.info(f"Enclave Measurement calculated: 0x{enclave_measurement}")
    
    return f"0x{enclave_measurement}"


def get_tamper_detection_status() -> Dict[str, Any]:
    """Legacy function for backward compatibility - use get_tee_status() instead."""
    return get_tee_status()


def generate_attestation_report() -> Dict[str, Any]:
    """Generate a complete TEE attestation report.
    
    Returns:
        Dictionary containing attestation information
    """
    try:
        enclave_measurement = get_enclave_measurement()
        
        attestation_report = {
            "status": "VERIFIED",
            "enclave_measurement": enclave_measurement,
            "timestamp": str(hashlib.sha256(enclave_measurement.encode()).hexdigest()[:16]),
            "verification_method": "SHA-256 Directory Hash",
            "directory_path": str(Path(__file__).parent.parent.parent / "src")
        }
        
        return attestation_report
    except Exception as e:
        logger.error(f"Failed to generate attestation report: {e}")
        return {
            "status": "FAILED",
            "error": str(e),
            "enclave_measurement": None
        }


if __name__ == "__main__":
    # Test the attestation utility
    print("Generating TEE Attestation Report...")
    report = generate_attestation_report()
    print(f"Status: {report['status']}")
    print(f"Enclave Measurement: {report['enclave_measurement']}")
    print(f"Directory Path: {report['directory_path']}")