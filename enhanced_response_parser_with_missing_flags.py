#!/usr/bin/env python3
"""
Enhanced FetchAPI Response Parser with Missing Flags
Focuses on extracting API response structure and properties with comprehensive missing data detection
"""
import re
import json
from typing import Dict, Any, List
from datetime import datetime
from collections import Counter

class EnhancedFetchAPIResponseParser:
    def __init__(self):
        """Initialize parser with response extraction patterns"""
        self.prefix_patterns = [
            # Order matters - most specific first!
            (r'^fetchAPI\s+failed(?:\s+for\s+url:?)?', 'fetchAPI failed'),
            (r'^fetchAPI\s+\d+', 'fetchAPI 400'),
            (r'^fetchAPI(?=\s+https?://)', 'fetchAPI'),
            (r'^fetchAPI', 'fetchAPI'),
        ]
        
        # Define expected response properties for different API types
        self.api_response_patterns = {
            'GetCardPaymentAcceptPoint': [
                '@odata.context',
                'AcceptPageUrl', 
                'AcceptPageSubmitUrl',
                'MessageOrigin',
                'AcceptPageContent',
                'PaymentConnectorId',
                'NotReloadAcceptPageContentWhenAmountChanged'
            ],
            'default': [
                '@odata.context',
                'value'
            ]
        }
        
    def parse_message_for_response(self, message: str) -> Dict[str, Any]:
        """Parse fetchAPI message focusing on response extraction with missing flags"""
        try:
            result = self._enhanced_response_parse_with_flags(message)
            return self._add_response_missing_flags(result, message)
        except Exception as e:
            return {
                "error": f"Response parsing failed: {str(e)}",
                "message_preview": message[:200] + "...",
                "extraction_attempted": True,
                "response_missing_flags": {
                    "response_extraction_failed": True,
                    "response_structure_missing": True,
                    "api_properties_missing": True,
                    "data_quality_alert": "CRITICAL - Response extraction failure"
                }
            }
    
    def _enhanced_response_parse_with_flags(self, message: str) -> Dict[str, Any]:
        """Advanced semantic parsing focusing on response structure"""
        
        # Extract and normalize the prefix
        normalized_prefix, remaining_message = self._extract_and_normalize_prefix(message)
        
        if not normalized_prefix:
            return {
                "error": "Not a fetchAPI message or unrecognized pattern",
                "raw_message": message,
                "prefix_detection_attempted": True
            }
        
        # Extract HTTP URL
        http_pattern = r'(https?://[^\s]+)'
        http_match = re.search(http_pattern, remaining_message)
        
        if not http_match:
            return {
                "error": "Could not find HTTP URL in message",
                "message_prefix": normalized_prefix,
                "url_extraction_attempted": True,
                "raw_remaining": remaining_message[:200] + "..."
            }
        
        api_url = http_match.group(1)
        url_end = http_match.end()
        after_url = remaining_message[url_end:].lstrip()
        
        # Identify API type for response structure expectations
        api_type = self._identify_api_type(api_url)
        
        print(f"🎯 NORMALIZED PREFIX: '{normalized_prefix}'")
        print(f"🌐 EXTRACTED URL: '{api_url}'")
        print(f"🔍 API TYPE: '{api_type}'")
        print(f"📦 AFTER URL: '{after_url[:100]}...'")
        
        # Extract response structure first (immediately after URL)
        response_data, response_end_pos = self._extract_response_structure(after_url)
        after_response = after_url[response_end_pos:].lstrip() if response_end_pos > 0 else after_url
        
        # Extract remaining components (request, duration, cookies)
        remaining_components = self._extract_remaining_components(after_response)
        
        return {
            "message_prefix": normalized_prefix,
            "api_url": api_url,
            "api_type": api_type,
            "response_structure": response_data,
            "request_data": remaining_components.get('request_data'),
            "duration": remaining_components.get('duration'),
            "cookies": remaining_components.get('cookies'),
            "extraction_method": "enhanced_response_parsing_with_flags",
            "message_type": "error" if normalized_prefix in ['fetchAPI 400', 'fetchAPI failed'] else "success"
        }
    
    def _extract_and_normalize_prefix(self, message: str) -> tuple:
        """Extract and normalize the fetchAPI prefix"""
        for regex_pattern, normalized_prefix in self.prefix_patterns:
            match = re.match(regex_pattern, message, re.IGNORECASE)
            if match:
                matched_text = match.group(0)
                remaining = message[len(matched_text):].strip()
                return normalized_prefix, remaining
        return None, message
    
    def _identify_api_type(self, api_url: str) -> str:
        """Identify API type based on URL patterns"""
        # Specific API endpoints
        if 'GetCardPaymentAcceptPoint' in api_url:
            return 'GetCardPaymentAcceptPoint'
        elif 'GetStateProvinces' in api_url:
            return 'GetStateProvinces'
        elif 'GetAddressFromZipCode' in api_url:
            return 'GetAddressFromZipCode'
        elif 'GetActivePrices' in api_url:
            return 'GetActivePrices'
        elif 'MFIATPInventoryDynamic' in api_url:
            return 'MFIATPInventoryDynamic'
        elif 'RetrieveCardPaymentAcceptResult' in api_url:
            return 'RetrieveCardPaymentAcceptResult'
        elif 'GetCategoryPaths' in api_url:
            return 'GetCategoryPaths'
        elif 'GetByIds' in api_url:
            return 'GetProductsByIds'
        elif 'GetSalesOrderDetailsByTransactionId' in api_url:
            return 'GetSalesOrderDetails'
        elif 'MFIUpdateConfirmationPageStatus' in api_url:
            return 'MFIUpdateConfirmationPageStatus'
        elif 'MFIEmailSubscription' in api_url:
            return 'MFIEmailSubscription'
        
        # External service APIs
        elif 'affirm.com' in api_url:
            return 'AffirmPromoAPI'
        elif 'atlas.microsoft.com' in api_url:
            return 'MicrosoftMapsAPI'
        elif 'unbxd.io' in api_url:
            return 'UnbxdRecommendationAPI'
        
        # Dynamics 365 Commerce API categories
        elif '/Commerce/Carts(' in api_url and '/Checkout' in api_url:
            return 'CartCheckout'
        elif '/Commerce/Carts(' in api_url and '/Copy' in api_url:
            return 'CartCopy'
        elif '/Commerce/Carts(' in api_url and '/UpdateCartLines' in api_url:
            return 'CartUpdateLines'
        elif '/Commerce/Carts(' in api_url and '/AddCartLines' in api_url:
            return 'CartAddLines'
        elif '/Commerce/Carts(' in api_url and '/RemoveCartLines' in api_url:
            return 'CartRemoveLines'
        elif '/Commerce/Carts(' in api_url and '/UpdateLineDeliverySpecifications' in api_url:
            return 'CartUpdateDelivery'
        elif '/Commerce/Carts(' in api_url and '/RemoveDiscountCodes' in api_url:
            return 'CartRemoveDiscounts'
        elif '/Commerce/Carts(' in api_url and api_url.endswith(')?api-version=7.3'):
            return 'CartGetDetails'
        elif '/Commerce/Carts(' in api_url:
            return 'CartOperations'
        
        # Generic Commerce API fallbacks
        elif 'retail.dynamics.com/Commerce' in api_url:
            return 'DynamicsCommerceAPI'
        
        # If still no match found
        else:
            return 'UnknownAPI'
    
    def _extract_response_structure(self, text: str) -> tuple:
        """Extract the first JSON block as the response structure"""
        if not text or not text.startswith('{'):
            return None, 0
        
        # Extract the first complete JSON block
        json_block, end_pos = self._extract_json_block(text, 0)
        if json_block:
            try:
                # Try to parse as regular JSON first
                response_obj = json.loads(json_block)
                return {
                    "raw_response": json_block,
                    "parsed_response": response_obj,
                    "response_properties": list(response_obj.keys()) if isinstance(response_obj, dict) else [],
                    "response_size_bytes": len(json_block),
                    "parsing_method": "json"
                }, end_pos
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract properties from JavaScript object literal
                properties = self._extract_js_object_properties(json_block)
                return {
                    "raw_response": json_block,
                    "parsing_error": "JavaScript object literal format",
                    "response_properties": properties,
                    "response_size_bytes": len(json_block),
                    "parsing_method": "js_object_literal"
                }, end_pos
        
        return None, 0
    
    def _extract_js_object_properties(self, js_object_text: str) -> List[str]:
        """Extract property names from JavaScript object literal format"""
        properties = []
        
        # Pattern to match property names in JS object format
        # Handles both quoted and unquoted property names
        patterns = [
            r"'([^']+)'\s*:",  # Single quoted properties
            r'"([^"]+)"\s*:',  # Double quoted properties  
            r"([a-zA-Z_@][a-zA-Z0-9_@]*)\s*:",  # Unquoted properties
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, js_object_text)
            properties.extend(matches)
        
        # Remove duplicates and return
        return list(set(properties))
    
    def _extract_json_block(self, text: str, start_pos: int) -> tuple:
        """Extract complete JSON block with nested brace handling"""
        if start_pos >= len(text) or text[start_pos] != '{':
            return None, start_pos
        
        brace_count = 0
        current_pos = start_pos
        in_string = False
        escape_next = False
        
        while current_pos < len(text):
            char = text[current_pos]
            
            if escape_next:
                escape_next = False
            elif char == '\\':
                escape_next = True
            elif char == '"' and not escape_next:
                in_string = not in_string
            elif not in_string:
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        return text[start_pos:current_pos + 1], current_pos + 1
            
            current_pos += 1
        
        return text[start_pos:], len(text)
    
    def _extract_remaining_components(self, text: str) -> Dict[str, Any]:
        """Extract request data, duration, and cookies from remaining text"""
        components = {}
        current_pos = 0
        json_blocks = []
        durations = []
        
        while current_pos < len(text):
            # Skip whitespace
            while current_pos < len(text) and text[current_pos].isspace():
                current_pos += 1
            
            if current_pos >= len(text):
                break
            
            # Look for JSON blocks
            if text[current_pos] == '{':
                json_block, end_pos = self._extract_json_block(text, current_pos)
                if json_block:
                    json_blocks.append(json_block)
                    current_pos = end_pos
                else:
                    current_pos += 1
            
            # Look for undefined
            elif text[current_pos:current_pos+9] == 'undefined':
                current_pos += 9
            
            # Look for duration (decimal number)
            else:
                duration_match = re.match(r'(\d+\.\d+)', text[current_pos:])
                if duration_match:
                    durations.append(duration_match.group(1))
                    current_pos += len(duration_match.group(1))
                else:
                    current_pos += 1
        
        # Assign components
        if json_blocks:
            components['request_data'] = json_blocks[0] if len(json_blocks) >= 1 else None
            components['cookies'] = json_blocks[1] if len(json_blocks) >= 2 else "{}"
        else:
            components['request_data'] = None
            components['cookies'] = "{}"
        
        components['duration'] = durations[0] if durations else None
        
        return components
    
    def _add_response_missing_flags(self, result: Dict[str, Any], original_message: str) -> Dict[str, Any]:
        """Add comprehensive response-focused missing data flags"""
        
        response_flags = {
            "response_extraction_failed": False,
            "response_structure_missing": False,
            "response_properties_missing": [],
            "api_properties_missing": [],
            "response_size_alert": None,
            "response_parsing_failed": False,
            "expected_vs_actual_properties": {},
            "data_quality_alert": None,
            "response_completeness_score": 0.0
        }
        
        # Check if response extraction succeeded
        response_structure = result.get('response_structure')
        if not response_structure:
            response_flags["response_extraction_failed"] = True
            response_flags["response_structure_missing"] = True
            response_flags["data_quality_alert"] = "CRITICAL - No response structure found"
            response_flags["response_completeness_score"] = 0.0
        else:
            # Analyze response structure
            actual_properties = response_structure.get('response_properties', [])
            parsing_method = response_structure.get('parsing_method', 'unknown')
            
            if not actual_properties:
                response_flags["response_parsing_failed"] = True
                response_flags["data_quality_alert"] = "HIGH - No response properties extracted"
                response_flags["response_completeness_score"] = 0.0
            else:
                # Check response properties based on API type
                api_type = result.get('api_type', 'default')
                expected_properties = self.api_response_patterns.get(api_type, self.api_response_patterns['default'])
                
                missing_properties = [prop for prop in expected_properties if prop not in actual_properties]
                response_flags["response_properties_missing"] = missing_properties
                response_flags["api_properties_missing"] = missing_properties  # For compatibility
                
                # Calculate completeness score
                found_properties = len(expected_properties) - len(missing_properties)
                response_flags["response_completeness_score"] = (found_properties / len(expected_properties)) * 100 if expected_properties else 0.0
                
                # Set expected vs actual
                response_flags["expected_vs_actual_properties"] = {
                    "expected": expected_properties,
                    "actual": actual_properties,
                    "missing": missing_properties
                }
                
                # Check response size
                response_size = response_structure.get('response_size_bytes', 0)
                if response_size > 50000:  # Large response
                    response_flags["response_size_alert"] = f"LARGE - Response size: {response_size} bytes"
                elif response_size < 50:  # Very small response
                    response_flags["response_size_alert"] = f"SMALL - Response size: {response_size} bytes"
                
                # Determine overall quality
                if len(missing_properties) == 0:
                    response_flags["data_quality_alert"] = f"GOOD - All expected response properties present ({parsing_method})"
                elif len(missing_properties) <= 2:
                    response_flags["data_quality_alert"] = f"MEDIUM - Some response properties missing ({parsing_method})"
                else:
                    response_flags["data_quality_alert"] = f"HIGH - Many response properties missing ({parsing_method})"
        
        # Add general missing flags for other components
        general_flags = {
            "prefix_missing": not bool(result.get("message_prefix")),
            "url_missing": not bool(result.get("api_url")),
            "request_data_missing": not bool(result.get("request_data")),
            "duration_missing": not bool(result.get("duration")),
            "cookies_missing": not bool(result.get("cookies")) or result.get("cookies") == "{}",
            "critical_failure": bool(result.get("error"))
        }
        
        # Combine flags
        result["response_missing_flags"] = response_flags
        result["general_missing_flags"] = general_flags
        
        return result

def test_response_parser():
    """Test the response parser with GetCardPaymentAcceptPoint example"""
    parser = EnhancedFetchAPIResponseParser()
    
    print("🚀 TESTING ENHANCED RESPONSE PARSER WITH MISSING FLAGS")
    print("=" * 80)
    
    # Test message from your example
    test_message = """fetchAPI https://scu1qudx3s612095292-rs.su.retail.dynamics.com/Commerce/Carts('ba15de1b-4301-4cc1-8630-11e11f49400a')/GetCardPaymentAcceptPoint?api-version=7.3 { '@odata.context': 'https://scu1qudx3s612095292-rs.su.retail.dynamics.com/Commerce/$metadata#Microsoft.Dynamics.Commerce.Runtime.DataModel.CardPaymentAcceptPoint', AcceptPageUrl: '', AcceptPageSubmitUrl: '', MessageOrigin: 'https://uat.mattressfirm.com', AcceptPageContent: '<script>test content</script>', PaymentConnectorId: 'f0340cca-5ed9-4577-a59b-436d5db1c9d6', NotReloadAcceptPageContentWhenAmountChanged: false} {"cardPaymentAcceptSettings":{"HostPageOrigin":"https://uat.mattressfirm.com"}} 1614.77 {}"""
    
    print(f"Input: {test_message[:200]}...")
    
    result = parser.parse_message_for_response(test_message)
    
    print(f"\n✅ PREFIX: '{result.get('message_prefix', 'NULL')}'")
    print(f"🌐 URL: {result.get('api_url', 'NULL')}")
    print(f"🔍 API TYPE: {result.get('api_type', 'NULL')}")
    
    # Show response structure
    response_structure = result.get('response_structure')
    if response_structure:
        print(f"\n📦 RESPONSE ANALYSIS:")
        print(f"   • Response Size: {response_structure.get('response_size_bytes', 0)} bytes")
        print(f"   • Properties Found: {response_structure.get('response_properties', [])}")
    
    # Show missing flags
    response_flags = result.get('response_missing_flags', {})
    print(f"\n🚨 RESPONSE MISSING FLAGS:")
    print(f"   • Response Completeness: {response_flags.get('response_completeness_score', 0):.1f}%")
    print(f"   • Quality Alert: {response_flags.get('data_quality_alert', 'None')}")
    print(f"   • Missing Properties: {response_flags.get('response_properties_missing', [])}")
    
    expected_vs_actual = response_flags.get('expected_vs_actual_properties', {})
    if expected_vs_actual:
        print(f"   • Expected: {expected_vs_actual.get('expected', [])}")
        print(f"   • Actual: {expected_vs_actual.get('actual', [])}")

if __name__ == "__main__":
    test_response_parser()