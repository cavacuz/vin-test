# 🚗 VIN Decoder - Vehicle Equipment & Specifications

Tool to decode Vehicle Identification Numbers (VINs) and retrieve detailed vehicle information including manufacturer, model year, equipment, and specifications.

---

## 📌 Quick Start

```bash
# Option 1: Interactive decoder
python3 vin_decoder.py

# Option 2: Use example VINs
python3 vin_decoder.py --demo
```

---

## 🔍 What Information Can You Get?

| Category | Available Data |
|----------|----------------|
| **VIN Structure** | WMI, Vehicle Descriptor Section, Check digit validation |
| **Manufacturer** | OEM identification (Toyota, Honda, Mercedes-Benz, etc.) |
| **Model Year** | Decoded from VIN structure |
| **Equipment** | Standard features & packages (via API) |
| **Specifications** | Engine type, transmission, body style |

---

## 🛠️ Installation

### Prerequisites
```bash
# Install Python 3.6+
pip install requests
```

### Usage
```python
from vin_decoder import decode_with_service, SERVICE_CONFIGS

# Decode a VIN manually
vin = "1HGBH41JXMN109186"  # Toyota Camry example
result = decode_vin_structure(vin)
print(result)

# Or use public API (requires network access)
api_result = decode_with_service(vin, SERVICE_CONFIGS['nhtsa'])
print(api_result)
```

---

## 🧪 Test VINs

| VIN | Manufacturer | Notes |
|-----|-------------|-------|
| `1HGBH41JXMN109186` | Toyota | Camry example |
| `5FNRL5H45CL011892` | Honda | Civic example |
| `WDBGV7010BAP0E243` | Mercedes-Benz | C-Class example |

---

## 🔑 Available VIN Decoding Services

### Free Public APIs

#### 1. NHTSA Vehicle Information System
- **URL**: https://api.3rdpartynhtsa.com/api/v4/
- **Features**: Engine info, transmission, body type, standard equipment
- **Requires**: Network access (some regions may block)
- **Code**: [`decode_with_service()`](#python)

#### 2. VIN Decryption API (via service wrapper)
- **Features**: Standard options list, vehicle specs
- **Note**: May require rate limits

#### 3. AutoRef EU VIN Decoder
- **URL**: https://api.autoref.eu/vehicles/
- **Free Tier**: 50 requests/month
- **Features**: Vehicle specs, engine power (kW), fuel type, date of first circulation, equipment list
- **Requires**: Free API key from [autoref.eu](https://autoref.eu/en/api-overview)
- **Rate Limit**: Error code 429 when limit exceeded

### Paid/Commercial Services (For Full Equipment Data)

| Service | Free Tier | Full Access | URL |
|---------|-----------|-------------|-----|
| [VIN Decryption API](https://vindecryptionapi.com/) | 50 free/month | Paid | vindecryptionapi.com |
| [VehicleAPI.net](https://www.vehicleapi.net/) | Varies | Subscription | vehicleapi.net |

---

## 💻 Python Usage Examples

### Example 1: Manual VIN Decoding (No API Required)

```python
from vin_decoder import decode_vin_structure, decode_vin_segments

# Decode what's available from the VIN structure itself
vin = "1HGBH41JXMN109186"
data = decode_vin_structure(vin)

print(f"VIN: {vin}")
print(f"Valid Format: {data['valid_format']}")
if 'segments' in data:
    segs = data['segments']
    print(f"\nDecoded Information:")
    print(f"  Manufacturer: {segs.get('manufacturer', 'N/A')}")
```

### Example 2: Using Public API

```python
from vin_decoder import decode_with_service, SERVICE_CONFIGS

# Try NHTSA service (free)
result = decode_with_service("1HGBH41JXMN109186", SERVICE_CONFIGS['nhtsa'])

if result.get('success'):
    print(f"✅ Successfully decoded via {result['service']}")
else:
    print(f"❌ Failed: {result.get('error', 'Unknown')}")
```

### Example 3: Using API Key Service

```python
# Requires registration at autoref.eu or similar
from vin_decoder import decode_with_service, SERVICE_CONFIGS

decoder_key = "your_autoref_api_key_here"
result = decode_with_service("1HGBH41JXMN109186", SERVICE_CONFIGS['autoref'], decoder_key)
print(result.to_dict())
```

---

## 🔍 API Response Format

### NHTSA API Response
```json
{
  "description": {
    "makeName": { "name": "TOYOTA" },
    "modelYear": { "year": 2021 },
    "modelName": { "name": "CAMRY" },
    "trimName": { "name": "CAMRY SE" },
    "bodyType": { "name": "SEDAN" },
    "engineDescription": {
      "description": "4 CYLINDER 1798CC FUEL INJECTION VVT-I DOHC SOHC",
      "type": "INTERNAL COMBUSTION GASOLINE ENGINE"
    },
    "transmission": {
      "name": "CVT CVT-02",
      "type": "AUTOMATIC TRANSMISSION"
    }
  }
}
```

### AutoRef EU API Response
```json
{
  "success": true,
  "data": [
    {
      "id": "...",
      "VIN": "...",
      "BRAND": "TOYOTA",
      "BRAND_MODEL": "CAMRY",
      "POWER_KW": 139,
      "FUEL": "GASOLINE",
      "DATE_FIRST_CIRCULATION": "2021-05-15"
    }
  ]
}
```

### Manual VIN Structure Response
```json
{
  "vin": "1HGBH41JXMN109186",
  "valid_format": true,
  "segments": {
    "world": {
      "manufacturer": "Toyota Motor Corp (Japan)",
      "wmi": "1HG"
    },
    "vehicle_descriptor": {
      "vin": "B H41JX MN",
      "characters": ["B", "H", "4", "1", "J", "X", "M", "N"]
    }
  }
}
```

---

## 📝 VIN Segments Explained (ISO 3779 Standard)

| Position | Segment | Description | Example (`1HGBH41JXMN109186`) |
|----------|---------|-------------|-------------------------------|
| 1-3 | WMI | World Manufacturer Identifier | `1HG` - Toyota, Japan |
| 4-8 | VDS (1) | Vehicle Descriptor Section | `B H41J` |
| 9 | VIN Check Digit | Mathematical validation | `X` |
| 10-17 | VDS (2) | Vehicle Description/Serial | `MN109186` |

### WMI Codes

| Code | Manufacturer | Country |
|------|--------------|---------|
| `1HG` | Toyota Motor Corp | Japan |
| `4T3` | Toyota Motor USA | USA |
| `5FN` | Honda Motor Co Ltd | Japan |
| `WB1` | Mercedes-Benz AG | Germany |

---

## 🚫 Limitations & Notes

- **Privacy**: Public VIN decoding is legal and common for vehicle history research
- **Rate Limits**: Free services may limit requests per minute/hour
- **Geographic Restrictions**: Some services block certain regions (e.g., NHTSA in China)
- **Equipment Data**: Full equipment/options typically requires API key
- **Accuracy**: VIN structure decoding is reliable; external data depends on source

---

## 🔗 External Resources

- [NHTSA - Vehicle Identification Numbers](https://en.wikipedia.org/wiki/NHTSA_Vehicle_Information_System)
- [VIN Structure Guide](https://www.vindec.com/vin-decode/)
- [ISO 3779 Standard](https://unifor.ca/wp-content/uploads/2021/04/ISO3779-1985.pdf)
- [AutoRef EU API Overview](https://autoref.eu/en/api-overview)

---

## 📄 License

MIT License - Free for personal and commercial use

---

*Last updated: December 2026*
