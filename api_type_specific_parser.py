#!/usr/bin/env python3
"""
API-Type-Specific Response Parser
================================
Customized parsing and extraction for different API types based on their unique response structures
"""

import json
import csv
import re
from collections import defaultdict, Counter
from datetime import datetime
from abc import ABC, abstractmethod

class APITypeParser(ABC):
    """Base class for API-specific parsers"""
    
    @abstractmethod
    def can_parse(self, url: str) -> bool:
        """Check if this parser can handle the given URL"""
        pass
    
    @abstractmethod
    def parse_response(self, response_text: str) -> dict:
        """Parse the response text for this API type"""
        pass
    
    @abstractmethod
    def get_api_type(self) -> str:
        """Get the API type name"""
        pass

class DynamicsCommerceParser(APITypeParser):
    """Parser for Dynamics 365 Commerce APIs"""
    
    def can_parse(self, url: str) -> bool:
        commerce_patterns = [
            r'dynamics\.com/Commerce/',
            r'/Carts\(',
            r'/GetCardPaymentAcceptPoint',
            r'/UpdateCartLines',
            r'/AddCartLines',
            r'/GetAddressFromZipCode',
            r'/GetStateProvinces',
            r'/GetActivePrices'
        ]
        return any(re.search(pattern, url, re.IGNORECASE) for pattern in commerce_patterns)
    
    def get_api_type(self) -> str:
        return "DynamicsCommerce"
    
    def parse_response(self, response_text: str) -> dict:
        """Parse Dynamics Commerce response with OData support"""
        try:
            # Try direct JSON parsing first
            return self._parse_json(response_text)
        except:
            pass
        
        try:
            # Handle JavaScript object literal format
            return self._parse_js_object(response_text)
        except:
            pass
        
        # Manual extraction for complex cases
        return self._manual_extraction(response_text)
    
    def _parse_json(self, text: str) -> dict:
        """Try direct JSON parsing"""
        return json.loads(text)
    
    def _parse_js_object(self, text: str) -> dict:
        """Parse JavaScript object literal"""
        # Extract the main object
        cleaned = text.strip()
        if not (cleaned.startswith('{') or cleaned.startswith('[')):
            # Find first JSON-like structure
            match = re.search(r'[\{\[].*[\}\]]', cleaned, re.DOTALL)
            if match:
                cleaned = match.group()
        
        # Convert JS to JSON
        # Handle common patterns
        cleaned = re.sub(r"(\w+):", r'"\1":', cleaned)  # Unquoted keys
        cleaned = re.sub(r"'([^']*)'", r'"\1"', cleaned)  # Single quotes
        cleaned = re.sub(r'undefined', 'null', cleaned)
        
        # Handle string concatenation
        cleaned = re.sub(r'"\s*\+\s*"', '', cleaned)
        
        return json.loads(cleaned)
    
    def _manual_extraction(self, text: str) -> dict:
        """Manual extraction for Dynamics responses"""
        data = {}
        
        # OData context
        context_match = re.search(r"'@odata\.context':\s*'([^']*)'", text)
        if context_match:
            data['@odata.context'] = context_match.group(1)
        
        # Count
        count_match = re.search(r"'@odata\.count':\s*(\d+)", text)
        if count_match:
            data['@odata.count'] = int(count_match.group(1))
        
        # Value array
        value_match = re.search(r"'value':\s*(\[.*?\])", text, re.DOTALL)
        if value_match:
            try:
                value_text = value_match.group(1)
                # Try to parse the array
                data['value'] = json.loads(value_text)
            except:
                data['value'] = f"Array with {value_text.count('{')} items"
        
        # Common Commerce fields
        commerce_fields = [
            'AcceptPageUrl', 'AcceptPageSubmitUrl', 'MessageOrigin',
            'PaymentConnectorId', 'CartId', 'CustomerId', 'ChannelId',
            'ZipCode', 'City', 'State', 'County', 'RecId'
        ]
        
        for field in commerce_fields:
            pattern = f"'{field}':\\s*'([^']*)'|'{field}':\\s*(\\d+|true|false|null)"
            match = re.search(pattern, text)
            if match:
                value = match.group(1) or match.group(2)
                if value in ['true', 'false']:
                    data[field] = value == 'true'
                elif value.isdigit():
                    data[field] = int(value)
                else:
                    data[field] = value
        
        return data

class AffirmAPIParser(APITypeParser):
    """Parser for Affirm Promo API"""
    
    def can_parse(self, url: str) -> bool:
        return 'affirm.com' in url.lower() and '/api/promos/' in url.lower()
    
    def get_api_type(self) -> str:
        return "AffirmPromo"
    
    def parse_response(self, response_text: str) -> dict:
        """Parse Affirm API response"""
        try:
            # Affirm responses are usually clean JSON
            return json.loads(response_text)
        except json.JSONDecodeError:
            # Handle JavaScript object format
            cleaned = response_text.strip()
            
            # Convert object literal to JSON
            cleaned = re.sub(r"(\w+):", r'"\1":', cleaned)
            cleaned = re.sub(r"'([^']*)'", r'"\1"', cleaned)
            
            try:
                return json.loads(cleaned)
            except:
                return self._extract_affirm_data(response_text)
    
    def _extract_affirm_data(self, text: str) -> dict:
        """Extract Affirm-specific data manually"""
        data = {}
        
        # Affirm-specific patterns
        patterns = {
            'ala': r"ala:\s*'([^']*)'",
            'html_ala': r"html_ala:\s*[\"']([^\"']*)[\"']",
            'promo_style': r"promo_style:\s*'([^']*)'",
            'merchant_ari': r"merchant_ari:\s*'([^']*)'",
            'loan_type': r"loan_type:\s*'([^']*)'",
            'promo_prequal_enabled': r"promo_prequal_enabled:\s*(true|false)",
        }
        
        for key, pattern in patterns.items():
            match = re.search(pattern, text)
            if match:
                value = match.group(1)
                if value in ['true', 'false']:
                    data[key] = value == 'true'
                else:
                    data[key] = value
        
        return data

class MicrosoftMapsParser(APITypeParser):
    """Parser for Microsoft Maps/Atlas API"""
    
    def can_parse(self, url: str) -> bool:
        return 'atlas.microsoft.com' in url.lower()
    
    def get_api_type(self) -> str:
        return "MicrosoftMaps"
    
    def parse_response(self, response_text: str) -> dict:
        """Parse Microsoft Maps response"""
        try:
            return json.loads(response_text)
        except:
            # Manual extraction for Maps API
            data = {}
            
            # Common Maps API fields
            patterns = {
                'summary': r'"summary":\s*({[^}]*})',
                'results': r'"results":\s*(\[.*?\])',
                'query': r'"query":\s*"([^"]*)"',
                'numResults': r'"numResults":\s*(\d+)',
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, response_text)
                if match:
                    try:
                        if key in ['summary', 'results']:
                            data[key] = json.loads(match.group(1))
                        elif key == 'numResults':
                            data[key] = int(match.group(1))
                        else:
                            data[key] = match.group(1)
                    except:
                        data[key] = match.group(1)
            
            return data

class APITypeSpecificExtractor:
    """Main extractor with API-type-specific parsing"""
    
    def __init__(self):
        self.parsers = [
            DynamicsCommerceParser(),
            AffirmAPIParser(),
            MicrosoftMapsParser()
        ]
        self.stats = defaultdict(int)
        self.parsed_responses = defaultdict(list)
        self.parsing_success = defaultdict(int)
        self.parsing_failures = defaultdict(list)
    
    def identify_api_type(self, url: str) -> str:
        """Identify API type from URL"""
        # Commerce APIs
        if re.search(r'dynamics\.com/Commerce/', url, re.IGNORECASE):
            if 'GetCardPaymentAcceptPoint' in url:
                return 'GetCardPaymentAcceptPoint'
            elif 'UpdateCartLines' in url:
                return 'CartUpdateLines'
            elif 'AddCartLines' in url:
                return 'CartAddLines'
            elif 'GetAddressFromZipCode' in url:
                return 'GetAddressFromZipCode'
            elif 'GetStateProvinces' in url:
                return 'GetStateProvinces'
            elif 'GetActivePrices' in url:
                return 'GetActivePrices'
            elif 'Copy' in url:
                return 'CartCopy'
            elif '/Carts(' in url and url.endswith('?api-version=7.3'):
                return 'CartGetDetails'
            else:
                return 'DynamicsCommerceAPI'
        
        # Affirm API
        elif 'affirm.com' in url and '/api/promos/' in url:
            return 'AffirmPromoAPI'
        
        # Microsoft Maps
        elif 'atlas.microsoft.com' in url:
            return 'MicrosoftMapsAPI'
        
        # Default
        else:
            return 'UnknownAPI'
    
    def get_parser_for_url(self, url: str) -> APITypeParser:
        """Get the appropriate parser for a URL"""
        for parser in self.parsers:
            if parser.can_parse(url):
                return parser
        return None
    
    def extract_and_parse_response(self, log_message: str) -> dict:
        """Extract and parse response with API-specific handling"""
        # Extract fetchAPI pattern
        pattern = r'fetchAPI\s+(https?://[^\s]+)\s+(.+?)(?:\s+[\d.]+\s*\{[^}]*\})?$'
        match = re.search(pattern, log_message.strip())
        
        if not match:
            return None
        
        url = match.group(1)
        response_text = match.group(2).strip()
        
        # Identify API type
        api_type = self.identify_api_type(url)
        
        # Get appropriate parser
        parser = self.get_parser_for_url(url)
        
        result = {
            'url': url,
            'api_type': api_type,
            'response_size': len(response_text),
            'raw_response': response_text[:500] + '...' if len(response_text) > 500 else response_text
        }
        
        # Parse with appropriate parser
        if parser:
            try:
                parsed_data = parser.parse_response(response_text)
                result['parsed_response'] = parsed_data
                result['parsing_method'] = f"{parser.get_api_type()}_specific"
                result['parsing_success'] = True
                self.parsing_success[api_type] += 1
            except Exception as e:
                result['parsing_error'] = str(e)
                result['parsing_success'] = False
                self.parsing_failures[api_type].append(str(e)[:100])
        else:
            # Fallback to generic parsing
            try:
                result['parsed_response'] = json.loads(response_text)
                result['parsing_method'] = 'generic_json'
                result['parsing_success'] = True
            except:
                result['parsed_response'] = response_text
                result['parsing_method'] = 'raw_string'
                result['parsing_success'] = False
        
        self.stats[api_type] += 1
        self.parsed_responses[api_type].append(result)
        
        return result
    
    def analyze_csv_file(self, filename: str):
        """Analyze CSV file with API-specific parsing"""
        print("🔧 API-TYPE-SPECIFIC RESPONSE PARSING ANALYSIS")
        print("=" * 60)
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                processed = 0
                for row in csv_reader:
                    message = row.get('Message', '')
                    
                    if 'fetchAPI' in message:
                        result = self.extract_and_parse_response(message)
                        if result:
                            processed += 1
                            
                            if processed % 50 == 0:
                                print(f"📈 Processed {processed} fetchAPI calls...")
                    
                    if processed >= 200:  # Limit for demo
                        break
                        
        except Exception as e:
            print(f"❌ Error: {e}")
            return
        
        self.print_analysis_results()
    
    def print_analysis_results(self):
        """Print comprehensive analysis results"""
        print("\n" + "=" * 60)
        print("📊 API-TYPE-SPECIFIC PARSING RESULTS")
        print("=" * 60)
        
        total_apis = sum(self.stats.values())
        print(f"📋 Total APIs Analyzed: {total_apis}")
        
        print(f"\n📈 API TYPE BREAKDOWN:")
        for api_type, count in sorted(self.stats.items(), key=lambda x: x[1], reverse=True):
            success_rate = (self.parsing_success.get(api_type, 0) / count) * 100 if count > 0 else 0
            print(f"   📌 {api_type}: {count} calls ({success_rate:.1f}% parsing success)")
        
        # Show examples for each API type
        print(f"\n🔍 PARSED RESPONSE EXAMPLES BY API TYPE:")
        for api_type, responses in self.parsed_responses.items():
            if responses:
                print(f"\n   🎯 {api_type.upper()}:")
                example = responses[0]
                print(f"      URL: {example['url'][:60]}...")
                print(f"      Size: {example['response_size']} bytes")
                print(f"      Parsing: {example.get('parsing_method', 'N/A')}")
                print(f"      Success: {example.get('parsing_success', False)}")
                
                if example.get('parsing_success') and 'parsed_response' in example:
                    parsed = example['parsed_response']
                    if isinstance(parsed, dict):
                        print(f"      Structure: Dict with {len(parsed)} keys")
                        print(f"      Keys: {list(parsed.keys())[:5]}...")
                        
                        # Show relevant data for each API type
                        if api_type == 'GetAddressFromZipCode':
                            if '@odata.count' in parsed:
                                print(f"      Records Found: {parsed['@odata.count']}")
                            if 'value' in parsed and isinstance(parsed['value'], list):
                                print(f"      Address Records: {len(parsed['value'])}")
                                if parsed['value']:
                                    sample = parsed['value'][0]
                                    if isinstance(sample, dict):
                                        addr_info = {k: v for k, v in sample.items() 
                                                   if k in ['ZipCode', 'City', 'State', 'County']}
                                        print(f"      Sample Address: {addr_info}")
                        
                        elif api_type == 'AffirmPromoAPI':
                            if 'promo' in parsed:
                                promo = parsed['promo']
                                if isinstance(promo, dict) and 'ala' in promo:
                                    print(f"      Promo Text: {promo['ala'][:50]}...")
                        
                        elif 'GetCardPaymentAcceptPoint' in api_type:
                            payment_fields = {k: v for k, v in parsed.items() 
                                            if k in ['PaymentConnectorId', 'MessageOrigin']}
                            if payment_fields:
                                print(f"      Payment Info: {payment_fields}")
                    
                    elif isinstance(parsed, list):
                        print(f"      Structure: List with {len(parsed)} items")
                    else:
                        print(f"      Content: {str(parsed)[:100]}...")
                
                if not example.get('parsing_success'):
                    error = example.get('parsing_error', 'Unknown error')
                    print(f"      Error: {error[:100]}...")
        
        # Parsing failure summary
        total_failures = sum(len(failures) for failures in self.parsing_failures.values())
        if total_failures > 0:
            print(f"\n⚠️  PARSING FAILURES SUMMARY:")
            print(f"   Total failures: {total_failures}")
            for api_type, failures in self.parsing_failures.items():
                if failures:
                    print(f"   {api_type}: {len(failures)} failures")

def main():
    """Main function"""
    extractor = APITypeSpecificExtractor()
    
    test_files = ['fetchapi_logs_sample.csv', 'fetchapi_logs.csv']
    
    for filename in test_files:
        try:
            extractor.analyze_csv_file(filename)
            break
        except:
            continue
    
    print(f"\n🕒 Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()