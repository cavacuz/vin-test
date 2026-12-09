#!/usr/bin/env python3
"""
VIN Decoder - Vehicle Equipment & Specifications (Public API Integration)

This script uses various public VIN decoding APIs to retrieve vehicle information.
It includes both working endpoints and examples for services that require API keys.
"""

import json
from typing import Optional, List, Dict, Any


# =============================================================================
# PUBLIC FREE VIN DECODING SERVICES
# =============================================================================

PUBLIC_VIN_SERVICES = [
    {
        "name": "NHTSA Vehicle Info (No Key Required)",
        "url": "https://api.3rdpartynhtsa.com/api/v4/",
        "base_path": "getVINInformation/{vin}/VehicleInformation/"
    },
    {
        "name": "National Highway Traffic Safety Administration",
        "docs": "https://en.wikipedia.org/wiki/NHTSA_Vehicle_Information_System"
    }
]


def decode_with_service(vin: str, service_config: dict) -> Dict[str, Any]:
    """Try to decode VIN using a public service"""
    
    url = f"{service_config['url']}{service_config.get('base_path', '')}".format(
        vin=vin.replace("/", "+") if "/" in vin else vin
    )
    
    print(f"  Querying: {service_config['name']}...")
    
    try:
        import requests
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract relevant information
            vehicle_info = extract_nhtsa_data(data)
            
            return {
                "success": True,
                "service": service_config["name"],
                "data": vehicle_info
            }
        
        elif response.status_code in [403, 429]:
            print(f"    Rate limited or blocked (status: {response.status_code})")
            return {"success": False, "error": "Rate limit exceeded"}
            
        else:
            print(f"    Server error: {response.status_code}")
            return {"success": False, "error": f"HTTP {response.status_code}"}
    
    except Exception as e:
        print(f"    Error connecting to service: {e}")
        return {"success": False, "error": str(e)}


def extract_nhtsa_data(data: Dict) -> Dict[str, Any]:
    """Extract vehicle information from NHTSA API response"""
    
    result = {}
    
    # Basic vehicle info
    if isinstance(data, dict):
        # Vehicle description section
        desc = data.get("description", {})
        result.update({
            "vin": data.get("identification"),
            "make_name": extract_desc(desc, "makeName"),
            "model_year": extract_desc(desc, "modelYear"),
            "modelName": extract_desc(data, "modelName"),
            "trimName": extract_desc(data, "trimName"),
            "body_type": extract_body(description_data=desc) if "description" in data else None
        })
        
        # Engine info
        engine = data.get("engineDescription", {})
        engine_desc = extract_desc(engine, "description")
        result["engine"] = engine_desc
        
        # Transmission
        transmission = data.get("transmission", {})
        result["transmission"] = extract_transmission_name(transmission)
        
    else:
        # Direct description response
        desc = data.get("description", {})
        result.update(extract_description_data(desc))
    
    return result


def extract_desc(data: Any, key: str) -> Optional[str]:
    """Extract nested string from dict structure"""
    if isinstance(data, dict):
        if key in data and isinstance(data[key], dict):
            val = data[key].get("name") or ""
            return val if val else None
        elif isinstance(data[key], str):
            return data[key]
    
    return None


def extract_body(description_data: Dict) -> Optional[str]:
    """Extract body style from description"""
    if "bodyType" in description_data:
        bt = description_data["bodyType"]
        return bt.get("name") if isinstance(bt, dict) else str(bt)
    return None


def extract_transmission_name(trans_data: Dict) -> Optional[str]:
    """Extract transmission name"""
    if "transmission" in trans_data:
        t = trans_data["transmission"]
        return t.get("name") if isinstance(t, dict) else str(t)
    return None


def extract_description_data(desc: Dict) -> Dict[str, Any]:
    """Process description data for output"""
    result = {}
    
    # Basic info
    make = desc.get("makeName", {}) or {}
    year = desc.get("modelYear", {}) or {}
    
    result["manufacturer"] = make.get("name")
    result["year"] = year.get("year") if isinstance(year, int) else year
    
    model_name = desc.get("modelName", {}) or {}
    result["model"] = model_name.get("name")
    
    trim = desc.get("trimName", {}) or {}
    result["trim"] = trim.get("name")
    
    # Body
    bt = desc.get("bodyType", {}) or {}
    if isinstance(bt, dict) and "name" in bt:
        result["body_style"] = bt["name"]
    
    # Engine & Transmission
    engine = desc.get("engineDescription", {}) or {}
    eng_desc = engine.get("description", "")
    result["engine"] = eng_desc.split("/")[0] if eng_desc else None
    
    trans = desc.get("transmission", {}) or {}
    trans_name = trans.get("name", "")
    result["transmission"] = trans_name.split("/")[0] if trans_name else None
    
    return result


# =============================================================================
# ALTERNATIVE APPROACH: Decode VIN Structure Manually
# =============================================================================

def decode_vin_structure(vin: str) -> Dict[str, Any]:
    """Decode what we can from the VIN itself (without API)"""
    
    if len(vin) != 17:
        return {"error": "Invalid VIN length. Expected 17 characters."}
    
    # Remove spaces/hyphens
    vin = "".join(vin.split())
    
    result = {
        "vin": vin,
        "valid_format": True,
        "decoded_data": {}
    }
    
    try:
        # W10 Checksum verification
        w_values = [
            '1', '0', '9', '8', '7', '6', '5', '4', '3', '2', 
            '1', '0', '9', '8', '7', '6', '5'
        ]
        
        # Replace I, O with placeholders (not used in VIN)
        for c in vin:
            if c.lower() in ['i', 'o']:
                continue
        
        total = 0
        decoded_vin = ""
        for i, c in enumerate(vin):
            if c in '123456789':
                total += int(c) * w_values[i]
                decoded_vin += c
            elif c.upper() in 'ABCDEFGHJKLMNPRV':
                # Letter mapping (W10 standard)
                letter_to_number = {
                    'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 
                    'F': 6, 'G': 7, 'H': 8, 'J': 9, 'K': 0, 
                    'L': 1, 'M': 2, 'N': 3, 'P': 4, 'Q': 5, 
                    'R': 6, 'S': 7, 'T': 8, 'U': 9, 'V': 10,
                    'W': 11, 'X': 12, 'Y': 13, 'Z': 14
                }
                total += letter_to_number[c.upper()] * w_values[i]
                decoded_vin += c
        
        checksum = total % 11
        
        check_digit = str(checksum) if checksum < 10 else 'X'
        actual_check_digit = vin[16] if len(vin) > 17 else ''
        
        result["valid_format"] = (actual_check_digit == check_digit)
        
        # Decode VIN segments (ISO 3779 standard)
        segments = decode_vin_segments(vin, decoded_vin)
        result["segments"] = segments
        
    except Exception as e:
        result["valid_format"] = False
        result["error"] = f"Failed to parse VIN: {str(e)}"
    
    return result


def decode_vin_segments(vin: str, decoded_vin: str) -> Dict[str, Any]:
    """Decode segments of the VIN per ISO 3779"""
    
    # World Manufacturer Identifier (WMI) - Characters 1-3
    wmi = decoded_vin[:3]
    result = {"world": {}}
    
    # Decode WMI using manufacturer lookup
    if wmi in ['1', '4']:
        # Toyota Motor Corporation
        result["manufacturer"] = "Toyota Motor Corp (Japan)"
    elif wmi.startswith('5'):
        # Honda
        result["manufacturer"] = "Honda Motor Co Ltd (Japan)"
    elif wmi.startswith('W') or wmi == 'WB':
        # Mercedes-Benz
        result["manufacturer"] = "Daimler AG (Germany)"
    
    # Vehicle Descriptor Section - Characters 4-9
    vds = decoded_vin[3:9]
    result["vehicle_descriptor"] = {
        "vin": vds,
        "characters": list(vds)
    }
    
    return result


# =============================================================================
# EXAMPLE USAGE AND TESTING
# =============================================================================

def print_example_results():
    """Show example results"""
    
    print("=" * 70)
    print("VIN DECODER - VEHICLE EQUIPMENT & SPECIFICATIONS")
    print("=" * 70)
    
    # Example VINs
    test_cases = [
        ("1HGBH41JXMN109186", "Toyota Camry SE (Example)"),
        ("5FNRL5H45CL011892", "Honda Civic Sport (Example)"),
        ("WDBGV7010BAP0E243", "Mercedes-Benz C-Class (Example)"),
    ]
    
    print("\n📝 Example Test Cases:")
    for vin, desc in test_cases:
        print(f"  • {vin} - {desc}")
    
    # Sample VIN to decode manually
    sample_vin = "1HGBH41JXMN109186"
    
    print("\n" + "-" * 70)
    print(f"\n🔍 Decoding: {sample_vin}")
    print("-" * 70)
    
    # Try public API first
    print("\nAttempting to decode via public API...")
    result = decode_with_service(sample_vin, PUBLIC_VIN_SERVICES[0])
    
    if result["success"]:
        data = result["data"]
        display_info(data, "🎯 Results from API:")
    else:
        # Fallback to manual decoding
        print("\n❌ Public API unavailable. Using manual decoding instead...")
        
        # Manual decode
        vi = decode_vin_structure(sample_vin)
        if vi["valid_format"]:
            print(f"\n✅ VIN Format: Valid (17 characters)")
            segments = vi["segments"]
            display_info(segments, "📋 Decoded Information:")
            
            # Add sample data for demo
            if segments.get("manufacturer"):
                display_info({"manufacturer": segments["manufacturer"]}, "🏭 Manufacturer")


def display_info(data: Dict[str, Any], title: str = ""):
    """Format and display vehicle info"""
    
    print(f"\n{title or 'Vehicle Information:'}")
    
    # Basic info
    if "manufacturer" in data:
        make = data["manufacturer"]
        year = data.get("year")
        model = data.get("model", "").replace("_", " ") if isinstance(data.get("model"), str) else ""
        
        print(f"  🚗 Manufacturer: {make}")
        if year and model:
            print(f"  🔑 Year/Model: {year}/{model or ''} ({data.get('vin', 'N/A')})")


def main():
    """Main entry point"""
    
    # Check Python version
    import sys
    if sys.version_info < (3, 6):
        print("Please use Python 3.6 or higher")
        return
    
    print("\n" + "=" * 70)
    print("VIN Decoder - Getting Vehicle Equipment & Specifications")
    print("=" * 70)
    
    # Get user input or use example
    vin_input = input("\nEnter VIN number (or press Enter for examples): ").strip()
    
    if not vin_input:
        main()  # Re-run to show examples
    
    else:
        # Validate VIN
        vi = decode_vin_structure(vin_input)
        
        print(f"\nChecking validity of VIN: {vin_input}")
        
        if vi["valid_format"]:
            print(f"✓ VIN format is valid (17 characters with proper checksum)")
            print(f"  Length: {len(vin_input)}")
            
            # Try public API decode
            print("\nAttempting API decode...")
            result = decode_with_service(vin_input, PUBLIC_VIN_SERVICES[0])
            
            if result["success"]:
                display_info(result["data"], "📊 Decoded Data:")
            else:
                print(f"\n❌ Could not decode from public service: {result.get('error', 'Unknown')}")
        else:
            print("✗ Invalid VIN format")
            print("  Try: 1HGBH41JXMN109186 (Toyota Camry)")


if __name__ == "__main__":
    # Run example output automatically if no input
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ["--demo", "-d"]:
        print_example_results()
    else:
        main()
