#!/usr/bin/env python3
"""
TEE Integrity Demo Script

Demonstrates the "Red-Alert" mechanism for TEE code integrity protection.

Usage:
1. Run this script to see normal operation
2. Modify any .py file in src/flare_guardian/agents/
3. Run again to see the system detect tampering
"""

import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from flare_guardian.tee.attestation import (
    initialize_startup_hash,
    check_integrity,
    get_tamper_detection_status
)

def demonstrate_normal_operation():
    """Show system working normally"""
    print("🔐 TEE Integrity System Demo")
    print("=" * 50)
    
    # Initialize the system
    print("\n1. Initializing TEE Startup Hash...")
    startup_hash = initialize_startup_hash()
    print(f"   Frozen Hash: {startup_hash[:16]}...")
    
    # Check integrity
    print("\n2. Performing Integrity Check...")
    integrity_result = check_integrity()
    print(f"   Status: {integrity_result['status']}")
    print(f"   Valid: {integrity_result['is_valid']}")
    
    # Get UI status
    print("\n3. UI Tamper Detection Status...")
    ui_status = get_tamper_detection_status()
    print(f"   Compromised: {ui_status['compromised']}")
    print(f"   Message: {ui_status['message']}")
    print(f"   Hash Display: {ui_status['hash_display']}")

def demonstrate_tamper_detection():
    """Simulate code modification and show detection"""
    print("\n" + "=" * 50)
    print("🚨 DEMONSTRATING TAMPER DETECTION")
    print("=" * 50)
    
    # Simulate a code change by temporarily modifying a file
    agents_dir = Path(__file__).parent / "src" / "flare_guardian" / "agents"
    test_file = agents_dir / "swarm.py"
    
    if test_file.exists():
        print(f"\n4. Simulating code modification...")
        print(f"   Target File: {test_file.name}")
        
        # Read original content
        with open(test_file, 'r') as f:
            original_content = f.read()
        
        try:
            # Add a temporary comment to simulate modification
            modified_content = original_content + "\n# TEMPORARY HACK TEST COMMENT\n"
            with open(test_file, 'w') as f:
                f.write(modified_content)
            
            print("   ✅ File modified - hash should now be different")
            
            # Wait a moment for file system sync
            time.sleep(1)
            
            # Check integrity after modification
            print("\n5. Checking integrity after modification...")
            integrity_result = check_integrity()
            print(f"   Status: {integrity_result['status']}")
            print(f"   Valid: {integrity_result['is_valid']}")
            
            # Show UI alert
            print("\n6. UI Response to Tampering...")
            ui_status = get_tamper_detection_status()
            print(f"   Compromised: {ui_status['compromised']}")
            print(f"   ALERT MESSAGE: {ui_status['message']}")
            print(f"   System Behavior: Panic Switch DISABLED")
            
            # Restore original file
            print("\n7. Restoring original file...")
            with open(test_file, 'w') as f:
                f.write(original_content)
            print("   ✅ File restored")
            
        except Exception as e:
            print(f"   ❌ Error during demo: {e}")
            # Attempt to restore
            try:
                with open(test_file, 'w') as f:
                    f.write(original_content)
            except:
                pass

def main():
    """Main demo function"""
    try:
        demonstrate_normal_operation()
        demonstrate_tamper_detection()
        
        print("\n" + "=" * 50)
        print("🎯 DEMO COMPLETE")
        print("=" * 50)
        print("\nKey Security Features Demonstrated:")
        print("• Startup hash frozen at application launch")
        print("• Real-time integrity checking")
        print("• Automatic UI alert on tampering")
        print("• Panic switch disable on compromise")
        print("• Visual red-alert indication")
        
    except Exception as e:
        print(f"Demo failed: {e}")

if __name__ == "__main__":
    main()