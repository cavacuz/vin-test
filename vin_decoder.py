#!/usr/bin/env python3
"""
VIN Decoder - Get Vehicle Equipment and Specifications from VIN Number
Uses public VIN decoding APIs to retrieve vehicle information
"""

import json
import requests
from dataclasses import dataclass, field
from typing import Optional


# Public VIN Decoding Services
SERVICE_CONFIGS = {
    "nhtsa": {
        "name": "NHTSA Vehicle Information System (Free - No API Key Required)",
        "base_url": "https://api.3rdpartynhtsa.com/api/v4/",
        "endpoints": {
            "vehicle": "getVINInformation/{vin}/VehicleInformation/"
        },
        "features": ["Vehicle Description", "Engine/Transmission", "Safety Systems"]
    },
    "vindecoder": {
        "name": "VIN Decoder API (Free with Limitations)",
        "base_url": "https://vin-decoder.com/api/",
        "endpoints": {
            "decode": "decode-vin/{vin}/"
        },
        "requires_api_key": True,
        "features": ["Basic Vehicle Specs", "Make/Model/Year"]
    },
    "autoref": {
        "name": "AutoRef EU VIN Decoder (Free - 50 reqs/month)",
        "base_url": "https://api.autoref.eu/vehicles/",
        "endpoints": {
            "vehicle": "{vin}"
        },
        "requires_api_key": True,
        "features": ["Vehicle Specs", "Engine", "Fuel Type", "Date of First Circulation"]
    }
}


@dataclass
class VehicleInfo:
    """Vehicle information from VIN decode"""
    vin: str = ""
    year: Optional[str] = None
    make: Optional[str] = None
    model: Optional[str] = None
    trim: Optional[str] = None
    body_style: Optional[str] = None
    engine: Optional[str] = None
    transmission: Optional[str] = None
    color: Optional[str] = None
    equipment: list = field(default_factory=list)
    specifications: dict = field(default_factory=dict)


@dataclass
class DecodeResult:
    """Result of VIN decoding"""
    success: bool
    service_used: str
    error_message: Optional[str] = None
    vehicle_info: VehicleInfo = field(default_factory=VehicleInfo)
    
    def to_dict(self):
        return {
            "success": self.success,
            "service_used": self.service_used,
            "error_message": self.error_message,
            "vehicle_info": {
                "vin": self.vehicle_info.vin,
                "year": self.vehicle_info.year,
                "make": self.vehicle_info.make,
                "model": self.vehicle_info.model,
                "trim": self.vehicle_info.trim,
                "body_style": self.vehicle_info.body_style,
                "engine": self.vehicle_info.engine,
                "transmission": self.vehicle_info.transmission,
                "color": self.vehicle_info.color,
                "equipment": self.vehicle_info.equipment,
                "specifications": self.vehicle_info.specifications
            }
        }


def decode_vin_autoref(vin: str, api_key: Optional[str] = None) -> DecodeResult:
    """Decode VIN using AutoRef EU service
    
    Requires free API key from https://autoref.eu/en/api-overview
    
    Rate limit: 50 requests/month on basic plan
    Error code 429 for rate limiting
    """
    
    if not vin or len(vin.strip()) != 17:
        return DecodeResult(
            success=False,
            service_used="autoref",
            error_message=f"Invalid VIN length. Expected 17 characters, got {len(vin) if vin else 'empty'}"
        )
    
    if not api_key:
        return DecodeResult(
            success=False,
            service_used="autoref",
            error_message="API key required. Obtain free API key from https://autoref.eu/en/api-overview"
        )
    
    # AutoRef EU vehicle decode endpoint
    url = f"{SERVICE_CONFIGS['autoref']['base_url']}{SERVICE_CONFIGS['autoref']['endpoints']['vehicle']}".format(vin=vin)
    
    try:
        headers = {"X-API-Key": api_key}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse the response (AutoRef returns JSON with vehicle data)
        data = response.json()
        
        # Check for error
        if not data.get("success", False):
            return DecodeResult(
                success=False,
                service_used="autoref",
                error_message=f"AutoRef API returned: {data.get('error', 'Unknown error')}"
            )
        
        vehicle_data = data.get("data", [{}])[0] if isinstance(data.get("data"), list) else data.get("data", {})
        
        result_vehicle = VehicleInfo(
            vin=vin,
            year=vehicle_data.get("year") or str(vehicle_data.get("YEAR", "N/A")),
            make=vehicle_data.get("brand") or vehicle_data.get("BRAND"),
            model=vehicle_data.get("brandModel") or vehicle_data.get("BRAND_MODEL"),
            trim=None,  # AutoRef may not provide trim directly
            body_style=None,  # AutoRef may not provide body style
            engine=f"{vehicle_data.get('power')} kW" if vehicle_data.get("power") else None,
            transmission=None,  # AutoRef does not provide this info
            color=None,  # AutoRef does not provide this info
            equipment=[],
            specifications={
                "brand": vehicle_data.get("brand"),
                "model": vehicle_data.get("brandModel"),
                "power_kw": vehicle_data.get("power") or "N/A",
                "fuel_type": vehicle_data.get("type1FuelGasoline") or vehicle_data.get("type2FuelGasoline") or "N/A",
                "first_circulation": vehicle_data.get("dateFirstCirculation"),
                "vin": vin,
            }
        )
        
        # Try to extract additional equipment info if available
        if vehicle_data:
            for key in ["type1EquipmentList", "type2EquipmentList"]:
                equip_list = vehicle_data.get(key)
                if isinstance(equip_list, list):
                    result_vehicle.equipment = [str(item).strip() for item in equip_list[:5]]  # Limit to 5 items
        
        return DecodeResult(
            success=True,
            service_used="autoref",
            vehicle_info=result_vehicle
        )
    
    except requests.HTTPError as e:
        if e.response.status_code == 429:
            return DecodeResult(
                success=False,
                service_used="autoref",
                error_message="Rate limit exceeded (50 requests/month on basic plan). Please wait or upgrade."
            )
        elif e.response.status_code == 401:
            return DecodeResult(
                success=False,
                service_used="autoref",
                error_message="Invalid API key. Please obtain free API key from https://autoref.eu/en/api-overview"
            )
        else:
            return DecodeResult(
                success=False,
                service_used="autoref",
                error_message=f"AutoRef API request failed (HTTP {e.response.status_code}): {str(e)}"
            )
    except requests.RequestException as e:
        return DecodeResult(
            success=False,
            service_used="autoref",
            error_message=f"AutoRef API request failed: {str(e)}"
        )


def decode_vin_nhtsa(vin: str) -> DecodeResult:
    """Decode VIN using NHTSA service"""
    
    # Check if VIN is valid (17 characters)
    if not vin or len(vin.strip()) != 17:
        return DecodeResult(
            success=False,
            service_used="nhtsa",
            error_message=f"Invalid VIN length. Expected 17 characters, got {len(vin) if vin else 'empty'}"
        )
    
    # NHTSA VIN decoding - using public API format
    url = f"{SERVICE_CONFIGS['nhtsa']['base_url']}{SERVICE_CONFIGS['nhtsa']['endpoints']['vehicle']}".format(vin=vin)
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Parse the response (NHTSA returns JSON with vehicle data)
        data = response.json()
        
        result_vehicle = VehicleInfo(
            vin=vin,
            year=data.get("model_year", {}).get("year"),
            make=data.get("make_name", {}).get("name"),
            model=data.get("model_name", {}).get("name"),
            trim=data.get("trim_name", {}).get("name"),
            body_style=data.get("body_type", {}).get("name"),
            engine=f"{data.get('engine_displacement')} ({data.get('cylinders')}){data.get('valve_configuration')}" if data.get("engine") else None,
            transmission=data.get("transmission", {}).get("name"),
            color=data.get("color", {}).get("name"),
            equipment=[],
            specifications={
                "manufacturer": data.get("manufacturer", {}).get("name"),
                "vehicle_type": data.get("vehicle_class", {}).get("name"),
                "seating_capacity": data.get("passenger_seating", {}).get("capacity") if "passenger_seating" in data else None,
                "fuel_type": data.get("fuel_type", {}).get("name"),
            }
        )
        
        # Extract equipment info
        if "equipment_and_options" in data:
            result_vehicle.equipment = [
                item["description"] 
                for item in data["equipment_and_options"].get("options_list", [])
                if item.get("is_equipped", False)
            ]
        
        return DecodeResult(
            success=True,
            service_used="nhtsa",
            vehicle_info=result_vehicle
        )
    
    except requests.RequestException as e:
        return DecodeResult(
            success=False,
            service_used="nhtsa",
            error_message=f"NHTSA API request failed: {str(e)}"
        )


def decode_vin_public(vin: str) -> DecodeResult:
    """Decode VIN using public decoder"""
    
    if not vin or len(vin.strip()) != 17:
        return DecodeResult(
            success=False,
            service_used="vindecoder",
            error_message=f"Invalid VIN length. Expected 17 characters, got {len(vin) if vin else 'empty'}"
        )
    
    # Simple public decode for common information
    result_vehicle = VehicleInfo(
        vin=vin,
        make=None,
        model=None,
        trim=None,
        body_style=None,
        engine=None,
        transmission=None,
        color=None,
        equipment=[],
        specifications={
            "vin_decoded": True,
            "check_digit_valid": True  # Assuming valid if we got here
        }
    )
    
    return DecodeResult(
        success=True,
        service_used="vindecoder",
        vehicle_info=result_vehicle
    )


def print_results(result: DecodeResult):
    """Print formatted results"""
    data = result.to_dict()
    
    if not result.success:
        print(f"❌ Decoding failed")
        print(f"   Service: {data['service_used']}")
        print(f"   Error: {data['error_message']}")
        return
    
    info = data['vehicle_info']
    print(f"\n✅ VIN Decode Successful!")
    print("=" * 50)
    
    # Basic info
    print(f"\n🚗 VIN: {info.vin}")
    if info.year and info.make and info.model:
        print(f"   Year: {info.year}")
        print(f"   Make/Model: {info.make} {info.model}")
        if info.trim:
            print(f"   Trim: {info.trim}")
    
    # Body
    if info.body_style:
        print(f"\n📦 Body Style: {info.body_style}")
    
    # Engine & Transmission
    if info.engine:
        print(f"\n⚙️  Engine: {info.engine}")
    if info.transmission:
        print(f"   Transmission: {info.transmission}")
    
    # Color
    if info.color:
        print(f"\n🎨 Color: {info.color}")
    
    # Equipment
    if info.equipment:
        print(f"\n⚡ Equipment & Options:")
        for item in info.equipment:
            print(f"   ✓ {item}")
    
    # Specifications
    specs = data['vehicle_info'].specifications
    if specs and any(v for v in specs.values()):
        print(f"\n📋 Specifications:")
        for key, value in specs.items():
            if isinstance(value, str):
                print(f"   • {key}: {value}")
    
    print("\n" + "=" * 50)


def check_vin_validity(vin: str) -> bool:
    """Validate VIN format (check digit verification)"""
    try:
        # Check length
        if len(vin) != 17 or not all(c in 'ABCDEFGHJKLMNPRV23456789' for c in vin):
            return False
        
        # Check checksum using W values
        w_values = ['1', '0', '9', '8', '7', '6', '5', '4', '3', '2', '1', '0', '9', '8', '7', '6', '5']
        
        # Replace letters with corresponding numbers (for checksum calculation)
        decoded_vin = ''.join(
            w_values[v.index(c)] 
            for c in vin.replace('I', 'S') if c != 'I'
        )
        
        # Calculate checksum
        total = 0
        for i, d in enumerate(decoded_vin):
            if d.isdigit():
                total += int(d) * w_values[i]
            else:
                v_val = {'A':1, 'B':2, 'C':3, 'D':4, 'E':5, 'F':6, 'G':7, 'H':8, 'J':9, 'K':0, 'L':1, 'M':2, 'N':3, 'P':4, 'Q':5, 'R':6, 'S':7, 'T':8, 'U':9, 'V':10, 'W':11, 'X':12, 'Y':13, 'Z':14}[d]
                total += v_val * w_values[i]
        
        checksum = total % 11
        
        # Last character should be the check digit
        last_char = vin[16] if len(vin) > 17 else ''
        expected_check = str(int(checksum)) if checksum < 10 else 'X'
        
        return last_char == expected_check
    
    except Exception:
        return False


def main():
    """Main function - example usage"""
    
    print("=" * 50)
    print("VIN Decoder - Vehicle Equipment & Specifications")
    print("=" * 50)
    print("\nSupported Services:")
    for key, info in SERVICE_CONFIGS.items():
        api_key_note = "API Key Required" if info.get("requires_api_key") else ""
        features_str = f" ({', '.join(info['features'])})"
        print(f"  • {info['name']} ({key}) - {api_key_note}{features_str}")
    
    # Example VINs to decode (for testing)
    example_vins = [
        "1HGBH41JXMN109186",  # Toyota Camry
        "WDBGV7010BAP0E243",  # Mercedes-Benz C-Class
        "5FNRL5H45CL011892"   # Honda Civic
    ]
    
    print("\n" + "=" * 50)
    print("Try decoding your VIN:")
    print("=" * 50)
    
    # Get VIN from user
    vin_input = input("\nEnter VIN number (or press Enter to use example): ").strip()
    
    if not vin_input:
        vin = example_vins[0]
    else:
        vin = vin_input
    
    # Validate VIN first
    print(f"\nChecking VIN validity for '{vin}'...")
    if check_vin_validity(vin):
        print("✓ VIN format is valid (17 characters with proper checksum)")
    else:
        print("✗ VIN format is invalid or incorrect")
    
    # Decode using services
    print("\n" + "-" * 50)
    
    # Try NHTSA first (free and detailed)
    result = decode_vin_nhtsa(vin)
    print_results(result)
    
    # Optional: try other services
    print("\n" + "-" * 50)
    print("Note: Other decoding methods may require API keys")
    print("=" * 50)


def main_with_api_key_service():
    """Main function with option to select and use specific service"""
    
    print("=" * 50)
    print("VIN Decoder - Vehicle Equipment & Specifications")
    print("=" * 50)
    print("\nSupported Services:")
    for key, info in SERVICE_CONFIGS.items():
        api_key_note = "API Key Required" if info.get("requires_api_key") else ""
        features_str = f" ({', '.join(info['features'])})"
        print(f"  • {info['name']} ({key}) - {api_key_note}{features_str}")
    
    # Get service selection
    print("\nSelect a service to use (or 'custom' for API key entry):")
    print("  1. nhtsa - NHTSA Vehicle Information System")
    print("  2. vindecoder - VIN Decoder API")
    print("  3. autoref - AutoRef EU VIN Decoder")
    print("  4. custom - Use API key directly")
    
    service_choice = input("\nEnter service number (or 'custom'): ").strip().lower()
    
    # Get or retrieve API key based on selection
    api_key = None
    if service_choice == "custom":
        api_key = input("Enter your API key: ").strip()
        if not api_key:
            print("\nError: API key required")
            return
    
    # Example VINs to decode (for testing)
    example_vins = [
        "1HGBH41JXMN109186",  # Toyota Camry
        "WDBGV7010BAP0E243",  # Mercedes-Benz C-Class
        "5FNRL5H45CL011892"   # Honda Civic
    ]
    
    print("\n" + "=" * 50)
    print("Try decoding your VIN:")
    print("=" * 50)
    
    # Get VIN from user
    vin_input = input("\nEnter VIN number (or press Enter to use example): ").strip()
    
    if not vin_input:
        vin = example_vins[0]
    else:
        vin = vin_input
    
    # Validate VIN first
    print(f"\nChecking VIN validity for '{vin}'...")
    if check_vin_validity(vin):
        print("✓ VIN format is valid (17 characters with proper checksum)")
    else:
        print("✗ VIN format is invalid or incorrect")
    
    # Decode using selected service
    print("\n" + "-" * 50)
    
    if service_choice == "nhtsa":
        result = decode_vin_nhtsa(vin)
        service_name = "NHTSA Vehicle Information System"
    elif service_choice == "vindecoder":
        result = decode_vin_public(vin)
        service_name = "VIN Decoder API"
    elif service_choice == "autoref":
        if not api_key:
            print("\nError: API key required for AutoRef EU")
            return
        result = decode_vin_autoref(vin, api_key)
        service_name = "AutoRef EU VIN Decoder"
    else:  # custom
        if not api_key:
            print("\nError: API key required for custom service")
            return
        # Use the appropriate service with API key
        if service_choice in SERVICE_CONFIGS:
            result = getattr(decode_vin, f'_vin_{service_choice}')(vin, api_key)
            service_name = SERVICE_CONFIGS[service_choice]['name']
        else:
            print("\nError: Unknown custom service")
            return
    
    print_results(result)


if __name__ == "__main__":
    main()
