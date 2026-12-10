/**
 * Main application - Integrates with AutoRef API
 * This is compiled by tsc/ts-node when running via npm
 */

import axios, { AxiosResponse } from 'axios';
import fs from 'fs';

const AUTOREF_API_KEY = 'MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05';
const AUTOREF_API_URL = 'https://api.autoref.eu/vehicles/{vin}';

class VINLookupService {
  private api: axios.Instance;

  constructor() {
    this.api = axios.create({
      baseURL: AUTOREF_API_URL,
      headers: {
        'X-API-Key': AUTOREF_API_KEY,
        'Accept': 'application/json'
      }
    });
  }

  async lookupVin(vin: string): Promise<AxiosResponse> {
    try {
      const response = await this.api.get('', { params: { vin } });
      console.log(`✅ Successfully retrieved VIN info for: ${vin}`);
      return response;
    } catch (error) {
      console.error(`❌ Error calling AutoRef API: ${error.message}`);
      throw error;
    }
  }

  saveToJson(data: any, outputPath: string): void {
    const jsonContent = JSON.stringify(data, null, 2);
    fs.writeFileSync(outputPath, jsonContent);
    console.log(`✅ JSON saved to: ${outputPath}`);
  }
}

// Main function to be called when this script runs
async function main() {
  const service = new VINLookupService();
  
  // Example usage - replace with your command line args
  const vinToLookup = 'WVWZZZ1JZXW000001';
  
  try {
    await service.lookupVin(vinToLookup);
  } catch (error) {
    console.error('Lookup failed');
    process.exit(1);
  }
}

main().catch(console.error);
