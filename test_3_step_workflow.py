#!/usr/bin/env python3
"""
Test complete AutoRef EU API 3-step workflow
"""

import json
import sys

# Add parent directory to path for relative imports
script_dir = __import__('pathlib').Path(__file__).parent
if str(script_dir) not in sys.path:
    sys.path.insert(0, str(script_dir))

from vin_decoder import decode_vin_autoref, DecodeResult

vin = "WP1ZZZ95ZKLB15431"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"

print("=" * 70)
print("Testing Complete AutoRef EU API 3-Step Workflow")
print("=" * 70)
print(f"\nVIN: {vin}")
print(f"API Key: {'*' * len(api_key)}\n")

result = decode_vin_autoref(vin, api_key)

if result.success:
    print("✅ DECODE SUCCESSFUL!")
    print("\n" + "=" * 70)
    print("Vehicle Information:")
    print("=" * 70)
    print(f"VIN: {result.vehicle.vin}")
    print(f"Year: {result.vehicle.year}")
    print(f"Make: {result.vehicle.make}")
    print(f"Model: {result.vehicle.model}")
    print(f"Trim: {result.vehicle.trim or 'N/A'}")
    
    if result.vehicle.engine:
        print(f"Engine: {result.vehicle.engine}")
    
    if result.vehicle.transmission:
        print(f"Transmission: {result.vehicle.transmission}")
    
    print("\n" + "=" * 70)
    print("Specifications:")
    print("=" * 70)
    for key, value in sorted(result.vehicle.specifications.items()):
        print(f"{key}: {value}")
else:
    print("❌ DECODE FAILED!")
    print(f"\nError: {result.error_message}")
