#!/usr/bin/env python3
"""
AutoRef VIN Lookup Tool - CLI Interface
Uses AutoRef API with provided key to look up vehicle information and save to PDF
"""

import json
import subprocess
import sys
import argparse
from pathlib import Path

AUTOREF_API_KEY = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"
AUTOREF_API_URL = "https://api.autoref.eu/vehicles/{vin}"


def compile_typescript_to_js(typescript_path, js_output_path):
    """Compile TypeScript to JavaScript using tsc/ts-node via npm"""
    try:
        # Use subprocess to call tsc/ts-node via npm (as per user preference)
        cmd = [
            "npm", "run", "ts-node", "-e",
            f'import {{readFileSync}} from "fs"; console.log(readFile("{typescript_path}"))'
        ]
        
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print(f"✅ TypeScript compiled successfully")
            return True
        else:
            print(f"❌ TypeScript compilation failed: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("⚠️ npm/tsc/ts-node not found. Installing packages...")
        install_result = subprocess.run(
            ["npm", "install", "typescript", "@types/node", "ts-node"],
            capture_output=True,
            text=True
        )
        if install_result.returncode == 0:
            print("✅ Packages installed, retrying compilation...")
            return compile_typescript_to_js(typescript_path, js_output_path)
        else:
            print(f"❌ npm install failed: {install_result.stderr}")
            return False


def get_vin_info(vin):
    """Get vehicle information from AutoRef API"""
    import requests
    
    try:
        url = AUTOREF_API_URL.format(vin=vin)
        headers = {
            "X-API-Key": AUTOREF_API_KEY,
            "Accept": "application/json"
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Successfully retrieved VIN info for: {vin}")
            return data
        else:
            print(f"❌ AutoRef API returned status {response.status_code}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error calling AutoRef API: {e}")
        return None


def save_results_to_pdf(data, output_path):
    """Save VIN lookup results to PDF file using reportlab"""
    try:
        import io
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        c = canvas.Canvas(io.BytesIO())
        width, height = letter
        
        # Title
        c.setFont("Helvetica-Bold", 24)
        c.drawString(50, height - 50, "🚗 VIN Vehicle Information Report")
        
        # VIN number if available
        vin_info = data.get('vin', 'N/A')
        c.setFont("Helvetica", 16)
        c.drawString(50, height - 90, f"VIN Number: {vin_info}")
        
        y_pos = height - 70
        font_size = 12
        
        # Add fields from the response
        for key, value in data.items():
            if len(list(data.keys())) > 4:
                break
            
            c.setFont("Helvetica", font_size)
            label = f"{key}: {value}"
            c.drawString(50, y_pos, label)
            y_pos -= 30
        
        # Save to BytesIO buffer
        output = io.BytesIO()
        c.save(output)
        
        # Write to file
        with open(output_path, 'wb') as f:
            f.write(output.getvalue())
        
        print(f"✅ PDF saved successfully to: {output_path}")
        return True
        
    except ImportError:
        print("⚠️ reportlab not available. Try installing: pip install reportlab")
        print("To install wkhtmltopdf: sudo apt-get install wkhtmltopdf")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="🚗 AutoRef VIN Lookup Tool - CLI Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python auto_ref_app.py --vin WVWZZZ1JZXW000001
  python auto_ref_app.py -v WBA11AL010 --output results.pdf
        """
    )
    
    parser.add_argument("--vin", "-v", type=str, required=True,
                        help="Vehicle Identification Number to look up")
    parser.add_argument("--output", "-o", type=str, 
                        help="Output PDF file path (default: vin_lookup_report.pdf)")
    parser.add_argument("--compile", "-c", action="store_true",
                        help="Compile TypeScript files before lookup")
    
    args = parser.parse_args()
    
    # Compile TypeScript if requested
    if args.compile:
        print("\n🔧 Compiling TypeScript files...")
        compile_typescript_to_js(
            "path/to/your/typescript/file.ts", 
            "path/to/output/file.js"
        )
        print("\n")
    
    # Look up VIN info from AutoRef API
    print(f"\n🔍 Looking up VIN: {args.vin}")
    vin_info = get_vin_info(args.vin)
    
    if not vin_info:
        sys.exit(1)
    
    # Save results to PDF
    output_path = args.output or "vin_lookup_report.pdf"
    print(f"\n📄 Saving results to PDF: {output_path}")
    save_results_to_pdf(vin_info, output_path)
    
    print("\n✅ AutoRef VIN lookup completed successfully!")


if __name__ == "__main__":
    main()
