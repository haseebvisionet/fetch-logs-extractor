#!/usr/bin/env python3
"""
Detailed GetAddressFromZipCode Response Extractor
===============================================
Extract and display the actual response data for GetAddressFromZipCode API
"""

import csv
import re
import json

def extract_getAddressFromZipCode_responses():
    """Extract actual GetAddressFromZipCode responses from the CSV"""
    
    print("🔍 EXTRACTING GetAddressFromZipCode RESPONSE DATA")
    print("=" * 60)
    
    responses = []
    
    try:
        with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            for row in csv_reader:
                message = row.get('Message', '')
                
                if 'GetAddressFromZipCode' in message and 'fetchAPI' in message:
                    # Extract the full response
                    pattern = r'fetchAPI\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+)'
                    match = re.search(pattern, message, re.IGNORECASE)
                    
                    if match:
                        url = match.group(1)
                        response_data = match.group(2).strip()
                        
                        # Split off timing and other metadata at the end
                        # Look for patterns like "123.45 {}" at the end
                        time_pattern = r'\s+[\d.]+\s+\{[^}]*\}$'
                        clean_response = re.sub(time_pattern, '', response_data)
                        
                        responses.append({
                            'url': url,
                            'response': clean_response,
                            'full_message': message
                        })
    
    except Exception as e:
        print(f"Error reading file: {e}")
        return
    
    # Display the responses
    print(f"📊 Found {len(responses)} GetAddressFromZipCode responses")
    print("\n" + "=" * 60)
    
    for i, resp in enumerate(responses, 1):
        print(f"\n🔍 RESPONSE {i}:")
        print(f"URL: {resp['url']}")
        print(f"Response Size: {len(resp['response'])} characters")
        print(f"\n📦 RAW RESPONSE DATA:")
        print("-" * 40)
        print(resp['response'])
        print("-" * 40)
        
        # Try to parse and structure the response
        try_parse_response(resp['response'], i)
        
        print("\n" + "=" * 60)

def try_parse_response(response_text, response_num):
    """Try to parse and structure the response"""
    print(f"\n🔧 PARSING ATTEMPT FOR RESPONSE {response_num}:")
    
    # Try JSON parsing first
    try:
        parsed = json.loads(response_text)
        print("✅ Successfully parsed as JSON:")
        print(json.dumps(parsed, indent=2))
        return
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON-like structures
    json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
    if json_match:
        json_content = json_match.group()
        print(f"📋 Found JSON-like structure ({len(json_content)} chars):")
        
        try:
            # Try to parse the extracted JSON
            parsed = json.loads(json_content)
            print("✅ Successfully parsed extracted JSON:")
            print(json.dumps(parsed, indent=2))
            return
        except json.JSONDecodeError:
            pass
        
        # Show the raw JSON structure
        print("📄 Raw JSON-like content:")
        print(json_content[:500] + "..." if len(json_content) > 500 else json_content)
    
    # Manual extraction of key information
    print("\n🔍 MANUAL INFORMATION EXTRACTION:")
    extract_address_info(response_text)

def extract_address_info(text):
    """Extract address-related information manually"""
    
    # Look for common address patterns
    patterns = {
        'odata_context': r"'@odata\.context':\s*'([^']*)'",
        'odata_count': r"'@odata\.count':\s*(\d+)",
        'zip_codes': r"'ZipCode':\s*'([^']*)'",
        'cities': r"'City':\s*'([^']*)'",
        'states': r"'State':\s*'([^']*)'",
        'counties': r"'County':\s*'([^']*)'",
        'record_id': r"'RecId':\s*(\d+)",
        'address_lines': r"'AddressLine[^']*':\s*'([^']*)'",
        'country': r"'Country':\s*'([^']*)'",
    }
    
    extracted_info = {}
    
    for key, pattern in patterns.items():
        matches = re.findall(pattern, text)
        if matches:
            if len(matches) == 1:
                extracted_info[key] = matches[0]
            else:
                extracted_info[key] = matches  # Multiple values
    
    if extracted_info:
        print("📍 Extracted Address Information:")
        for key, value in extracted_info.items():
            if isinstance(value, list) and len(value) > 3:
                print(f"   {key}: {value[:3]}... (and {len(value)-3} more)")
            else:
                print(f"   {key}: {value}")
    
    # Look for array structures
    array_match = re.search(r"'value':\s*(\[.*?\])", text, re.DOTALL)
    if array_match:
        print(f"\n📋 Found 'value' array structure")
        array_content = array_match.group(1)
        print(f"Array size: {len(array_content)} characters")
        
        # Count items in the array
        item_count = array_content.count('{')
        print(f"Estimated items in array: {item_count}")
        
        if item_count > 0:
            print(f"Array preview: {array_content[:300]}...")

def show_response_structure_examples():
    """Show examples of different response structure types"""
    
    print("\n" + "🏗️ GETADDRESSFROMZIPCODE API RESPONSE STRUCTURES")
    print("=" * 60)
    
    print("""
📋 EXPECTED RESPONSE STRUCTURE PATTERNS:

🟢 SUCCESS RESPONSE (fetchAPI):
{
  "@odata.context": "https://.../$metadata#Collection(...)",
  "@odata.count": 1,
  "value": [
    {
      "RecId": 123456789,
      "ZipCode": "77025",
      "City": "Houston", 
      "State": "TX",
      "County": "Harris",
      "Country": "US",
      "AddressLine1": "123 Main St",
      "AddressLine2": "",
      "Latitude": 29.7604,
      "Longitude": -95.3698
    }
  ]
}

❌ FAILED RESPONSE (fetchAPI failed):
fetchAPI failed https://...GetAddressFromZipCode?... 
Error: Network timeout / Connection refused / HTTP 500

⚠️ WARNING RESPONSE (fetchAPI 400):
fetchAPI 400 https://...GetAddressFromZipCode?... 
{
  "error": {
    "code": "InvalidParameter", 
    "message": "Invalid zip code format",
    "details": []
  }
}
""")

def main():
    """Main function"""
    extract_getAddressFromZipCode_responses()
    show_response_structure_examples()

if __name__ == "__main__":
    main()