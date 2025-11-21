#!/usr/bin/env python3
"""
Complete GetAddressFromZipCode Response Extractor
==============================================
Extract and display the complete GetAddressFromZipCode response with full parsing
"""

import csv
import re
import json

def extract_complete_response():
    """Extract complete GetAddressFromZipCode response"""
    
    print("🔍 COMPLETE GetAddressFromZipCode RESPONSE EXTRACTION")
    print("=" * 60)
    
    try:
        with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            count = 0
            for row in csv_reader:
                message = row.get('Message', '')
                
                if 'GetAddressFromZipCode' in message and 'fetchAPI' in message:
                    count += 1
                    print(f"\n📋 GETADDRESSFROMZIPCODE RESPONSE #{count}")
                    print("=" * 50)
                    
                    # Extract the response
                    pattern = r'fetchAPI\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+?)(?:\s+[\d.]+\s*\{[^}]*\})?$'
                    match = re.search(pattern, message.strip())
                    
                    if match:
                        url = match.group(1)
                        response_text = match.group(2).strip()
                        
                        print(f"🌐 URL: {url}")
                        print(f"📦 Response Size: {len(response_text)} characters")
                        
                        # Show raw response
                        print(f"\n📄 RAW RESPONSE DATA:")
                        print("-" * 40)
                        print(response_text)
                        print("-" * 40)
                        
                        # Parse the response
                        parsed_data = parse_full_response(response_text)
                        
                        print(f"\n🔧 PARSED STRUCTURE:")
                        if isinstance(parsed_data, dict):
                            for key, value in parsed_data.items():
                                if key == 'value' and isinstance(value, list):
                                    print(f"   {key}: Array with {len(value)} items")
                                    for i, item in enumerate(value):
                                        print(f"      Item {i+1}: {item}")
                                else:
                                    print(f"   {key}: {value}")
                        else:
                            print(f"   Raw content: {parsed_data}")
                        
                        print("\n" + "=" * 60)
                    
                    if count >= 2:  # Show first 2 for analysis
                        break
    
    except Exception as e:
        print(f"Error: {e}")

def parse_full_response(response_text):
    """Parse the complete response structure"""
    
    # Try JSON first
    try:
        return json.loads(response_text)
    except:
        pass
    
    # Manual parsing for GetAddressFromZipCode
    result = {}
    
    # Extract OData context
    context_match = re.search(r"'@odata\.context':\s*'([^']*)'", response_text)
    if context_match:
        result['@odata.context'] = context_match.group(1)
    
    # Extract the value array content
    value_match = re.search(r"value:\s*\[\s*\{([^}]+)\}", response_text)
    if value_match:
        value_content = value_match.group(1)
        
        # Parse the address record
        address_record = {}
        
        # Extract fields from the address record
        field_patterns = {
            'ZipPostalCode': r"ZipPostalCode:\s*'([^']*)'",
            'StreetName': r"StreetName:\s*'([^']*)'",
            'TimeZone': r"TimeZone:\s*(\d+)",
            'CountryRegionId': r"CountryRegionId:\s*'([^']*)'",
            'StateId': r"StateId:\s*'([^']*)'",
            'CountyId': r"CountyId:\s*'([^']*)'",
            'CityName': r"CityName:\s*'([^']*)'",
            'RecId': r"RecId:\s*(\d+)",
            'Latitude': r"Latitude:\s*([\d.-]+)",
            'Longitude': r"Longitude:\s*([\d.-]+)"
        }
        
        for field, pattern in field_patterns.items():
            match = re.search(pattern, value_content)
            if match:
                value = match.group(1)
                if field in ['RecId', 'TimeZone']:
                    address_record[field] = int(value) if value.isdigit() else value
                elif field in ['Latitude', 'Longitude']:
                    try:
                        address_record[field] = float(value)
                    except:
                        address_record[field] = value
                else:
                    address_record[field] = value
        
        result['value'] = [address_record] if address_record else []
    
    return result if result else response_text

def show_api_response_patterns():
    """Show different response patterns for fetchAPI calls"""
    
    print("\n🏗️ API RESPONSE PATTERNS FOR ALL SCENARIOS")
    print("=" * 60)
    
    print("""
🟢 SUCCESS PATTERN (fetchAPI):
fetchAPI https://scu1qudx3s6...GetAddressFromZipCode?$top=1&api-version=7.3 { 
  '@odata.context': 'https://.../$metadata#Collection(Microsoft.Dynamics.Commerce.Runtime.DataModel.ZipCodeInfo)', 
  value: [ 
    { 
      ZipPostalCode: '77025', 
      StreetName: '', 
      TimeZone: 0, 
      CountryRegionId: 'USA', 
      StateId: 'TX', 
      CountyId: 'HARRIS', 
      CityName: 'HOUSTON',
      RecId: 1234567890,
      Latitude: 29.7604,
      Longitude: -95.3698
    } 
  ] 
} 123.45 {}

❌ FAILED PATTERN (fetchAPI failed):
fetchAPI failed https://scu1qudx3s6...GetAddressFromZipCode?$filter=ZipCode eq '00000'&$top=1&api-version=7.3 
Network error: Connection timeout after 30s

⚠️ WARNING PATTERN (fetchAPI 400):
fetchAPI 400 https://scu1qudx3s6...GetAddressFromZipCode?$filter=ZipCode eq 'INVALID'&$top=1&api-version=7.3 {
  "error": {
    "code": "Microsoft.Dynamics.Commerce.Runtime.DataValidationException",
    "message": "Invalid zip code format provided",
    "details": [{
      "code": "InvalidParameter", 
      "message": "The zip code 'INVALID' does not match expected format",
      "target": "ZipCode"
    }]
  }
} 89.12 {}

📊 KEY DIFFERENCES:
- SUCCESS: Full response object with data array
- FAILED: Network/connection level failure, no response object  
- WARNING: HTTP error code (400, 404, 500) with error response object

🔧 PARSING STRATEGY BY API TYPE:
- GetAddressFromZipCode: Extract address records from 'value' array
- GetCardPaymentAcceptPoint: Extract payment connector details and HTML content
- AffirmPromoAPI: Extract promo text and configuration
- CartUpdateLines: Extract cart state and line items
- MicrosoftMapsAPI: Extract search results and location data
""")

def main():
    """Main function"""
    extract_complete_response()
    show_api_response_patterns()

if __name__ == "__main__":
    main()