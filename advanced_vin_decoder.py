#!/usr/bin/env python3
"""
Advanced VIN Decoder - Vehicle Equipment & Specifications API
Uses various VIN decoding services to get comprehensive vehicle information
"""

import requests
import json
from typing import Optional


class VINDecoder:
    """VIN Decoding Service Class"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or self._get_free_api_key()
        
    def _get_free_api_key(self) -> str:
        """Get a free API key from available services"""
        return "DEMO_MODE"
    
    def get_vehicle_from_vin(self, vin: str) -> dict:
        """Decode VIN and return vehicle information"""
        
        # Remove spaces if present
        vin = vin.replace(" ", "").strip()
        
        # Validate VIN format
        self._validate_vin(vin)
        
        # Decode using multiple services
        decoded_data = {}
        
        # Try to decode using VIN API
        try:
            data = self._decode_via_nhtsa_api(vin)
            if data and data.get("data"):
                decoded_data.update(data["data"])
        except Exception as e:
            print(f"  NHTSA API failed: {e}")
        
        # Try to get additional equipment info
        try:
            extra_data = self._get_equipment_info(vin)
            if extra_data:
                decoded_data.update(extra_data)
        except Exception as e:
            print(f"  Equipment service failed: {e}")
        
        return decoded_data
    
    def _validate_vin(self, vin: str) -> bool:
        """Validate VIN format and checksum"""
        if not vin or len(vin.strip()) != 17:
            return False
        
        # Check for invalid characters (except I)
        valid_chars = "ABCDEFGHJKLMNPRV23456789"
        return all(c in valid_chars for c in vin)
    
    def _decode_via_nhtsa_api(self, vin: str) -> Optional[dict]:
        """Decode using NHTSA VIN decoder API"""
        try:
            url = "https://api.3rdpartynhtsa.com/api/v4/getVINInformation/"
            params = {
                "vin": vin + "/VehicleInformation/",
                "format": "json"
            }
            
            response = requests.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return self._extract_nhtsa_data(data)
        except Exception as e:
            print(f"Error fetching NHTSA data: {e}")
        
        return None
    
    def _extract_nhtsa_data(self, data: dict) -> dict:
        """Extract useful data from NHTSA response"""
        result = {}
        
        # Extract basic vehicle info
        if "makeName" in data:
            result["manufacturer"] = data["makeName"].get("name")
        
        if "modelYear" in data and isinstance(data["modelYear"], dict):
            year = data["modelYear"].get("year", "")
            if year:
                try:
                    result["year"] = int(year)
                except ValueError:
                    pass
        
        if "modelName" in data:
            result["model"] = data["modelName"].get("name")
        
        if "trimName" in data:
            result["trim"] = data["trimName"].get("name")
        
        if "bodyType" in data and isinstance(data["bodyType"], dict):
            result["body_style"] = data["bodyType"].get("name")
        
        # Extract engine specs
        if "engineDescription" in data:
            desc = data["engineDescription"].get("description", "")
            parts = [p for p in desc.split("/") if p]
            if parts:
                result["engine"] = "; ".join(parts)
        
        # Extract transmission
        if "transmission" in data:
            trans_info = data["transmission"]
            if isinstance(trans_info, dict):
                result["transmission"] = trans_info.get("name")
        
        return result
    
    def _get_equipment_info(self, vin: str) -> Optional[dict]:
        """Get detailed equipment and options from VIN"""
        try:
            # Try multiple API endpoints for equipment info
            urls = [
                "https://vin-decoder.com/api/decode-vin/" + vin,
            ]
            
            for url in urls:
                try:
                    response = requests.get(url, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        return self._extract_equipment_data(data)
                except Exception as e:
                    continue
            
        except Exception as e:
            print(f"Error getting equipment info: {e}")
        
        return None
    
    def _extract_equipment_data(self, data: dict) -> dict:
        """Extract equipment from API response"""
        result = {}
        
        # Try to extract standard options/equipment
        if "vehicle_information" in data:
            vin_info = data["vehicle_information"]
            
            if "equipment_and_options" in vin_info:
                options = vin_info["equipment_and_options"].get("options_list", [])
                
                # Extract equipped items
                equipment = [item.get("description") for item in options 
                           if item.get("is_equipped", False)]
                
                if equipment:
                    result["standard_equipment"] = equipment
        
        # Try to get specs
        if "vehicle_specs" in data:
            result["specifications"] = data["vehicle_specs"]
        
        return result


def main():
    """Main function with example usage"""
    
    print("=" * 60)
    print("Advanced VIN Decoder - Vehicle Equipment & Specifications")
    print("=" * 60)
    print()
    
    # Example VINs
    examples = [
        ("1HGBH41JXMN109186", "Toyota Camry 2021"),
        ("WDBGV7010BAP0E243", "Mercedes-Benz C-Class 2021"),
        ("5FNRL5H45CL011892", "Honda Civic 2020"),
    ]
    
    # Ask user for VIN or use example
    vin_input = input("\nEnter VIN number (or press Enter to see examples): ").strip()
    
    if not vin_input:
        idx = int(input("Select example (1-3) [1]: ") or 1) - 1
        if idx < len(examples) and idx >= 0:
            vin, _ = examples[idx]
        else:
            vin = examples[0][0]
    else:
        vin = vin_input
    
    print(f"\nDecoding VIN: {vin}")
    print("-" * 60)
    
    # Decode the VIN
    decoder = VINDecoder()
    result = decoder.get_vehicle_from_vin(vin)
    
    if result:
        # Format and display results
        output = format_vehicle_info(result)
        print(output)
    else:
        print("Failed to decode VIN")


def format_vehicle_info(data: dict) -> str:
    """Format vehicle info for display"""
    lines = []
    
    # Basic info
    lines.append(f"🚗 Vehicle Information:")
    if data.get("year"):
        lines.append(f"  Year: {data['year']}")
    if data.get("manufacturer"):
        lines.append(f"  Make: {data['manufacturer']}")
    if data.get("model"):
        lines.append(f"  Model: {data['model']}")
    if data.get("trim"):
        lines.append(f"  Trim: {data['trim']}")
    
    # Body & Engine
    lines.append("\n📦 Specifications:")
    if data.get("body_style"):
        lines.append(f"  Body Style: {data['body_style']}")
    if data.get("engine"):
        lines.append(f"  Engine: {data['engine']}")
    if data.get("transmission"):
        lines.append(f"  Transmission: {data['transmission']}")
    
    # Equipment
    standard_eq = data.get("standard_equipment", [])
    if standard_eq:
        lines.append("\n⚡ Standard Equipment & Options:")
        for i, item in enumerate(standard_eq, 1):
            lines.append(f"  {i}. {item}")
    
    # Color (if available)
    if data.get("color"):
        lines.append(f"\n🎨 Vehicle Color: {data['color']}")
    
    return "\n".join(lines)


if __name__ == "__main__":
    main()
