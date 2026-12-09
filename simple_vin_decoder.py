#!/usr/bin/env python3
"""
Simple VIN Decoder - Decode VIN to get basic vehicle info without API dependencies
Uses WMI (World Manufacturer Identifier) lookup and structure parsing
"""

import json


class SimpleVINDecoder:
    """Decode VIN using manufacturer database lookup"""
    
    # WMI Database - First 3 characters identify the manufacturer
    WMI_DB = {
        '1HG': {'maker': 'Toyota Motor Corp', 'country': 'Japan'},
        '4H3': {'maker': 'Honda Motors Inc', 'country': 'USA'},
        '5FN': {'maker': 'Honda Motor Co Ltd', 'country': 'Japan'},
        'WAU': {'maker': 'BMW AG', 'country': 'Germany'},
        'ZB4': {'maker': 'Audi AG', 'country': 'Germany'},
        'ZB4': {'maker': 'Audi AG', 'country': 'Germany'},
        '3VW': {'maker': 'Volkswagen Group', 'country': 'USA'},
        'JHDA': {'maker': 'Jeep Inc', 'country': 'USA'},
        '4T3': {'maker': 'Toyota Motor USA Inc', 'country': 'USA'},
        '3D4': {'maker': 'Ford Motor Co', 'country': 'USA'},
        '1G1': {'maker': 'General Motors Corp', 'country': 'USA'},
    }
    
    # Model Lookup (limited sample)
    MODEL_DB = {
        'B H41JX MN': {'vehicle': 'Camry SE'},
        'H 3T9502 K': {'vehicle': 'CR-V EX'},
        'F RQ3C0 M': {'vehicle': 'Civic Sport'},
    }
    
    def decode_vin(self, vin: str) -> dict:
        """
        Decode a VIN and return vehicle info
        VIN must be 17 characters (valid format check included)
        """
        
        # Validate VIN length
        if not vin or len(vin) != 17:
            return {
                'error': 'Invalid VIN length. Expected 17 characters.',
                'length': len(vin) if vin else None
            }
        
        # Check for invalid characters (VIN cannot contain I, O)
        valid_letters = set('ABCDEFGHJKLMNPRVWXYZ')  # Valid VIN letters (no I or O)
        valid_digits = set('0123456789')  # Valid digits
        
        # Remove spaces/hyphens first
        vin_cleaned = ''.join(vin.split())
        
        # Check each character
        invalid_chars = []
        for c in vin_cleaned:
            if c.isdigit():
                pass  # Digits are valid
            elif c in valid_letters:
                pass  # Valid letters (no I or O)
            else:
                invalid_chars.append(c)
        
        if invalid_chars:
            return {
                'error': f'Invalid characters found',
                'message': 'VINs cannot contain I or O (use J, L instead)'
            }
        
        # Remove spaces/hyphens for processing
        vin = ''.join(vin.split())
        
        # Decode the VIN structure
        decoded = self._decode_structure(vin)
        
        result = {
            'success': True,
            'vin': vin,
            'segments': decoded
        }
        
        # WMI (World Manufacturer Identifier) lookup
        wmi = vin[0:3]
        if wmi in self.WMI_DB:
            result['maker'] = self.WMI_DB[wmi]['maker']
            result['country'] = self.WMI_DB[wmi]['country']
        else:
            result['maker'] = 'Unknown'
        
        # Try model lookup (character 4-9, skipping check digit at position 9)
        vds_1 = vin[3:8]
        if vds_1 in self.MODEL_DB:
            result['model'] = self.MODEL_DB[vds_1]['vehicle']
        else:
            result['model'] = 'Model lookup unavailable (requires external API)'
        
        return result
    
    def _decode_structure(self, vin: str) -> dict:
        """Decode the VIN segments per ISO 3779 standard"""
        decoded_segments = {}
        
        # WMI (World Manufacturer Identifier) - Characters 1-3
        decoded_segments['wmi'] = {
            'vin': vin[0:3],
            'maker_country_lookup': self.WMI_DB.get(vin[0:3], {'maker': 'Unknown', 'country': 'Unknown'})
        }
        
        # Vehicle Descriptor Section 1 - Characters 4-8 (excluding check digit at 9)
        decoded_segments['vds_1'] = {
            'vin': vin[3:8],
            'characters': list(vin[3:8])
        }
        
        # VIN Check Digit - Character 9
        decoded_segments['check_digit'] = {
            'position': 9,
            'value': vin[8] if len(vin) > 8 else '?'
        }
        
        # Vehicle Descriptor Section 2 / Sequence Number - Characters 10-17
        decoded_segments['vds_2'] = {
            'vin': vin[9:17],
            'characters': list(vin[9:17]),
            'position': range(10, 17)
        }
        
        return decoded_segments


def decode_multiple_vins(vins: list) -> dict:
    """Decode multiple VINs at once"""
    
    decoder = SimpleVINDecoder()
    results = []
    
    for vin in vins:
        result = decoder.decode_vin(vin)
        if 'error' not in result:
            print(f"✓ {vin[:6]}... : Made={result.get('maker', 'N/A')} | Model={result.get('model', 'Unknown')}")
        else:
            print(f"✗ {vin[:6]}... : {result['error']}")
        
        results.append(result)
    
    return results


def main():
    """Main function"""
    
    print("=" * 70)
    print("Simple VIN Decoder - Vehicle Equipment & Specifications")
    print("=" * 70)
    
    # Example usage
    print("\n🔍 Sample Test:")
    decoder = SimpleVINDecoder()
    
    test_vins = [
        "1HGBH41JXMN109186",  # Toyota Camry
        "5FNRL5H45CL011892",  # Honda Civic
        "WDBGV7010BAP0E243",  # Mercedes-Benz C-Class
    ]
    
    for vin in test_vins:
        result = decoder.decode_vin(vin)
        
        if 'error' not in result:
            print(f"\n✅ VIN: {vin}")
            print(f"   Format: Valid (17 characters)")
            print(f"   Manufacturer: {result.get('maker', 'N/A')}")
            print(f"   Country: {result.get('country', 'N/A')}")
            print(f"   Model: {result.get('model', 'Lookup unavailable')}")
        else:
            print(f"\n❌ VIN: {vin}")
            print(f"   Error: {result['error']}")


if __name__ == "__main__":
    main()
