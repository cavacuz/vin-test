import sys
sys.path.insert(0, '.')

from vin_decoder import decode_vin_autoref, DecodeResult

# Test with the provided VIN and the actual API key
vin = "WP1ZZZ95ZKLB15431"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"

print(f"\nTesting AutoRef EU integration for VIN: {vin}\n")
print("=" * 60)

result = decode_vin_autoref(vin, api_key=api_key)

if result.success:
    print("\n" + "=" * 60)
    print("✅ SUCCESS - AutoRef integration complete!")
    print(f"\n📊 Result Summary:")
    print(f"  Service Used: {result.service_used}")
    print(f"  Status: {result.status}")
    
    # Extract data from result object if available
    if hasattr(result, 'data'):
        print("\nDetailed Results:")
        for key, value in result.data.items():
            print(f"  {key}: {value}")
else:
    print("\n❌ FAILED")
    print(f"\nError Message:\n  {result.error_message}")
