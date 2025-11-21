#!/usr/bin/env python3
import re
import json

def parse_fetchapi_message_properly(message):
    """
    Advanced parser for fetchAPI messages with complex nested JSON structures
    """
    print(f"🔍 Advanced parsing: {message[:100]}...")
    
    # Pattern: fetchAPI URL REQUEST_JSON RESPONSE_DATA DURATION COOKIES_JSON
    
    # Step 1: Extract API URL (everything between 'fetchAPI ' and first ' {')
    url_match = re.search(r'fetchAPI\s+([^\s]+)', message)
    if not url_match:
        return {"error": "Could not extract API URL"}
    
    api_url = url_match.group(1)
    print(f"✅ API URL: {api_url[:50]}...")
    
    # Step 2: Find all the major JSON blocks by counting braces
    remaining = message[len(f"fetchAPI {api_url}"):]
    
    json_blocks = []
    current_block = ""
    brace_count = 0
    in_json = False
    
    i = 0
    while i < len(remaining):
        char = remaining[i]
        
        if char == '{':
            if not in_json:
                in_json = True
                current_block = "{"
                brace_count = 1
            else:
                current_block += char
                brace_count += 1
                
        elif char == '}' and in_json:
            current_block += char
            brace_count -= 1
            
            if brace_count == 0:
                json_blocks.append(current_block)
                current_block = ""
                in_json = False
                
        elif in_json:
            current_block += char
            
        i += 1
    
    print(f"✅ Found {len(json_blocks)} JSON blocks")
    
    # Step 3: Extract duration (number.number pattern)
    duration_match = re.search(r'\\s+(\\d+\\.\\d+)\\s+', remaining)
    duration = duration_match.group(1) if duration_match else None
    print(f"✅ Duration: {duration}")
    
    # Step 4: Assign JSON blocks based on context
    request_data = json_blocks[0] if len(json_blocks) > 0 else None
    
    # Look for response data (usually the largest JSON block or contains specific patterns)
    response_data = None
    if len(json_blocks) > 1:
        # Find the block that looks like a response (contains settings, configurations, etc.)
        for block in json_blocks[1:]:
            if ('settings' in block.lower() or 'config' in block.lower() or 
                'payment' in block.lower() or len(block) > 1000):
                response_data = block
                break
    
    # The last/remaining block is usually cookies
    cookies = json_blocks[-1] if len(json_blocks) > 1 else "{}"
    
    # Handle special case where response is "undefined"
    if "undefined" in message and not response_data:
        response_data = "undefined"
        cookies = json_blocks[-1] if json_blocks else "{}"
    
    result = {
        "api_url": api_url,
        "request_data": request_data,
        "response_data": response_data,
        "duration": duration,
        "cookies": cookies
    }
    
    # Print summary
    for key, value in result.items():
        if value:
            value_str = str(value)[:100] + "..." if len(str(value)) > 100 else str(value)
            print(f"  {key}: {value_str}")
        else:
            print(f"  {key}: NULL")
    
    return result

# Test with real log data
if __name__ == "__main__":
    # Test case 1: Simple Affirm API
    test1 = '''fetchAPI https://sandbox.affirm.com/api/promos/v2/SAH10A4RHW3XX9O8?amount=201016&page_type=cart&field=ala&use_promo=true&show_cta=false { promo: { ala: 'Starting at <strong>$182/mo or 0% APR</strong>', html_ala: "\\\"<a class='affirm-modal-trigger'>Starting at <strong><span class='affirm-ala-price'>$182</span>/mo or 0% APR</strong></a>\\\"", config: { promo_prequal_enabled: true, promo_style: 'adaptive', merchant_ari: 'ULAQVDFV1WB4YFRC', loan_type: 'installment', enabled_integrations: [], user_ari: '', toast_enabled: false } }} undefined 503.30 { headers: { ecid: 'e3ca60459163cba18853113eb129401951c8ab', 'x-request-id': 'iad1::mw5fg-1763591692240-673027b1971d' }, cookies: { zip_code: '77025', _msdyn365___cart_: 'p:5d498fd9-6be3-45b2-90a8-e0b5c32ca3e0', ECID: 'e3ca60459163cba18853113eb129401951c8ab', _msdyn365___checkout_cart_: 'p:ba15de1b-4301-4cc1-8630-11e11f49400a' }, timespan: 1.2404749998822808}'''
    
    print("="*60)
    print("TEST 1: Affirm API")
    print("="*60)
    result1 = parse_fetchapi_message_properly(test1)
    print("\\nRESULT:", json.dumps(result1, indent=2))
    
    # Test case 2: Complex Commerce API (shortened for testing)
    test2 = '''fetchAPI https://scu1qudx3s612095292-rs.su.retail.dynamics.com/Commerce/Carts('ba15de1b-4301-4cc1-8630-11e11f49400a')/GetCardPaymentAcceptPoint?api-version=7.3 { '@odata.context': 'https://scu1qudx3s612095292-rs.su.retail.dynamics.com/Commerce/$metadata#Microsoft.Dynamics.Commerce.Runtime.DataModel.CardPaymentAcceptPoint', AcceptPageUrl: '', AcceptPageSubmitUrl: '', MessageOrigin: 'https://uat.mattressfirm.com' } {"cardPaymentAcceptSettings":{"HostPageOrigin":"https://uat.mattressfirm.com","AdaptorPath":"https://uat.mattressfirm.com/Connectors","CardPaymentEnabled":false,"CardTokenizationEnabled":true}} 1614.77 {}'''
    
    print("\\n" + "="*60)
    print("TEST 2: Commerce API")
    print("="*60)
    result2 = parse_fetchapi_message_properly(test2)
    print("\\nRESULT:", json.dumps(result2, indent=2))