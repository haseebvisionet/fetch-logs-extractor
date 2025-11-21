#!/usr/bin/env python3
"""
GetAddressFromZipCode Detailed Response Analyzer
=============================================
Deep dive analysis of GetAddressFromZipCode API responses with full structure extraction
"""

import csv
import re
import json

def analyze_getAddressFromZipCode_responses():
    """Detailed analysis of GetAddressFromZipCode API responses"""
    
    print("🔍 GETADDRESSFROMZIPCODE API DETAILED RESPONSE ANALYSIS")
    print("=" * 70)
    
    responses = {
        'success': [],
        'failed': [],
        'warning': []
    }
    
    try:
        with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            
            for row in csv_reader:
                message = row.get('Message', '')
                
                if 'GetAddressFromZipCode' in message:
                    response_data = extract_getAddressFromZipCode_data(message)
                    if response_data:
                        response_type = classify_response(message)
                        responses[response_type].append(response_data)
    
    except Exception as e:
        print(f"Error: {e}")
        return
    
    print_response_analysis(responses)

def extract_getAddressFromZipCode_data(log_message):
    """Extract GetAddressFromZipCode response data"""
    
    # Standard success pattern
    success_pattern = r'fetchAPI\s+(https?://[^\s]+GetAddressFromZipCode[^\s]*)\s+(.+?)(?:\s+[\d.]+\s*\{[^}]*\})?$'
    match = re.search(success_pattern, log_message.strip())
    
    if match:
        url = match.group(1)
        response_text = match.group(2).strip()
        
        return {
            'url': url,
            'response_text': response_text,
            'parsed_data': parse_response_structure(response_text),
            'size': len(response_text)
        }
    
    return None

def classify_response(message):
    """Classify response type"""
    if 'fetchAPI failed' in message.lower():
        return 'failed'
    elif any(code in message for code in ['400', '401', '403', '404', '500']):
        return 'warning'
    else:
        return 'success'

def parse_response_structure(response_text):
    """Parse GetAddressFromZipCode response structure"""
    
    # Try JSON parsing first
    try:
        return json.loads(response_text)
    except:
        pass
    
    # Manual parsing for GetAddressFromZipCode specific structure
    parsed = {}
    
    # Extract OData context
    context_match = re.search(r"'@odata\.context':\s*'([^']*)'", response_text)
    if context_match:
        parsed['@odata.context'] = context_match.group(1)
    
    # Extract count
    count_match = re.search(r"'@odata\.count':\s*(\d+)", response_text)
    if count_match:
        parsed['@odata.count'] = int(count_match.group(1))
    
    # Extract value array
    value_match = re.search(r"'value':\s*(\[.*?\])", response_text, re.DOTALL)
    if value_match:
        value_text = value_match.group(1)
        
        # Try to parse the value array
        try:
            # Clean up JavaScript object format
            cleaned_value = clean_js_array(value_text)
            parsed['value'] = json.loads(cleaned_value)
        except:
            # Manual extraction of array items
            parsed['value'] = extract_address_records_manually(value_text)
    
    return parsed

def clean_js_array(js_array_text):
    """Clean JavaScript array format for JSON parsing"""
    
    cleaned = js_array_text
    
    # Fix object keys
    cleaned = re.sub(r"(\w+):", r'"\1":', cleaned)
    
    # Fix string values
    cleaned = re.sub(r"'([^']*)'", r'"\1"', cleaned)
    
    # Handle special values
    cleaned = re.sub(r'\bundefined\b', 'null', cleaned)
    cleaned = re.sub(r'\btrue\b', 'true', cleaned)
    cleaned = re.sub(r'\bfalse\b', 'false', cleaned)
    
    return cleaned

def extract_address_records_manually(array_text):
    """Extract address records manually when JSON parsing fails"""
    
    records = []
    
    # Split by object boundaries
    objects = re.findall(r'\{[^}]*\}', array_text)
    
    for obj_text in objects:
        record = {}
        
        # Extract common address fields
        patterns = {
            'RecId': r"RecId:\s*(\d+)",
            'ZipCode': r"ZipCode:\s*'([^']*)'",
            'City': r"City:\s*'([^']*)'",
            'State': r"State:\s*'([^']*)'", 
            'County': r"County:\s*'([^']*)'",
            'Country': r"Country:\s*'([^']*)'",
            'AddressLine1': r"AddressLine1:\s*'([^']*)'",
            'AddressLine2': r"AddressLine2:\s*'([^']*)'",
            'Latitude': r"Latitude:\s*([\d.-]+)",
            'Longitude': r"Longitude:\s*([\d.-]+)"
        }
        
        for field, pattern in patterns.items():
            match = re.search(pattern, obj_text)
            if match:
                value = match.group(1)
                if field in ['RecId']:
                    record[field] = int(value)
                elif field in ['Latitude', 'Longitude']:
                    record[field] = float(value) if value else None
                else:
                    record[field] = value
        
        if record:  # Only add non-empty records
            records.append(record)
    
    return records

def print_response_analysis(responses):
    """Print detailed analysis of all response types"""
    
    print(f"\n📊 RESPONSE TYPE SUMMARY:")
    print(f"   ✅ Success: {len(responses['success'])}")
    print(f"   ❌ Failed: {len(responses['failed'])}")
    print(f"   ⚠️  Warning: {len(responses['warning'])}")
    
    # Analyze success responses
    if responses['success']:
        print(f"\n🟢 SUCCESS RESPONSES (fetchAPI)")
        print("=" * 50)
        
        for i, response in enumerate(responses['success'], 1):
            print(f"\n📋 SUCCESS RESPONSE #{i}:")
            print(f"URL: {response['url']}")
            print(f"Size: {response['size']} bytes")
            
            parsed = response['parsed_data']
            if isinstance(parsed, dict):
                print(f"\n📦 PARSED STRUCTURE:")
                
                if '@odata.context' in parsed:
                    print(f"   Context: {parsed['@odata.context']}")
                
                if '@odata.count' in parsed:
                    print(f"   Record Count: {parsed['@odata.count']}")
                
                if 'value' in parsed:
                    value = parsed['value']
                    print(f"   Value Type: {type(value).__name__}")
                    
                    if isinstance(value, list):
                        print(f"   Address Records: {len(value)}")
                        
                        if value:
                            print(f"\n📍 ADDRESS RECORD DETAILS:")
                            for j, record in enumerate(value, 1):
                                print(f"      Record {j}:")
                                if isinstance(record, dict):
                                    for key, val in record.items():
                                        print(f"         {key}: {val}")
                                else:
                                    print(f"         Raw: {record}")
                                
                                if j >= 3:  # Limit to first 3 records
                                    if len(value) > 3:
                                        print(f"         ... and {len(value) - 3} more records")
                                    break
                    else:
                        print(f"   Value Content: {value}")
                
                print(f"\n📄 RAW RESPONSE SAMPLE:")
                sample_text = response['response_text'][:300]
                print(f"   {sample_text}{'...' if len(response['response_text']) > 300 else ''}")
            
            else:
                print(f"Response could not be structured - Raw text")
                print(f"Content: {str(parsed)[:200]}...")
    
    # Analyze failed responses
    if responses['failed']:
        print(f"\n🔴 FAILED RESPONSES (fetchAPI failed)")
        print("=" * 50)
        
        for i, response in enumerate(responses['failed'], 1):
            print(f"\nFAILED RESPONSE #{i}:")
            print(f"URL: {response['url']}")
            print(f"Error Info: {response.get('error_info', 'N/A')}")
    
    # Analyze warning responses
    if responses['warning']:
        print(f"\n🟡 WARNING RESPONSES (fetchAPI 400/error)")
        print("=" * 50)
        
        for i, response in enumerate(responses['warning'], 1):
            print(f"\nWARNING RESPONSE #{i}:")
            print(f"URL: {response['url']}")
            print(f"Error Data: {response.get('error_data', 'N/A')}")
    
    print(f"\n🏗️ EXPECTED STRUCTURE EXAMPLES:")
    print("""
🟢 GetAddressFromZipCode SUCCESS Response Structure:
{
  "@odata.context": "https://...Commerce/$metadata#Collection(Microsoft.Dynamics.Commerce.Runtime.DataModel.ZipCodeInfo)",
  "@odata.count": 1,
  "value": [
    {
      "RecId": 1234567890,
      "ZipCode": "77025",
      "City": "Houston", 
      "State": "TX",
      "County": "Harris",
      "Country": "US",
      "AddressLine1": "",
      "AddressLine2": "",
      "Latitude": 29.7604267,
      "Longitude": -95.36982
    }
  ]
}

❌ GetAddressFromZipCode FAILED Response:
fetchAPI failed https://...GetAddressFromZipCode?$filter=ZipCode eq '00000'&$top=1&api-version=7.3
Network timeout / Connection refused

⚠️ GetAddressFromZipCode WARNING Response:
fetchAPI 400 https://...GetAddressFromZipCode?$filter=ZipCode eq 'INVALID'&$top=1&api-version=7.3
{
  "error": {
    "code": "InvalidZipCode",
    "message": "The specified zip code format is invalid"
  }
}
""")

def main():
    """Main function"""
    analyze_getAddressFromZipCode_responses()

if __name__ == "__main__":
    main()