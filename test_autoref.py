#!/usr/bin/env python3
"""Test script for AutoRef EU integration"""

from vin_decoder import SERVICE_CONFIGS, decode_vin_autoref, DecodeResult

# Test with the provided VIN and a placeholder API key
vin = "WP1ZZZ95ZKLB15431"
api_key = "YOUR_API_KEY_HERE"  # Replace with actual API key

print(f"\nTesting AutoRef EU integration for VIN: {vin}\n")
print("=" * 60)

# Call the function directly and see the output
result = decode_vin_autoref(vin, api_key=api_key)

# Don't check result.success since we need to see the steps first

if result.success:
    print("\n✅ SUCCESS!")
    print("\n🚗 Vehicle Information:")
    print(f"   VIN:        {result.vehicle_info.vin}")
    print(f"   Year:       {result.vehicle_info.year}")
    print(f"   Make:       {result.vehicle_info.make}")
    print(f"   Model:      {result.vehicle_info.model}")
    if result.vehicle_info.trim:
        print(f"   Trim:       {result.vehicle_info.trim}")
    print("\n⚙️ Engine & Transmission:")
    print(f"   Engine:     {result.vehicle_info.engine}")
    print(f"   Transmission: {result.vehicle_info.transmission}")
    print("\n📋 Equipment:")
    for item in result.vehicle_info.equipment:
        print(f"   • {item}")
    
else:
    print("\n❌ FAILED")
    print(f"\nError Message:\n  {result.error_message}")