#!/usr/bin/env python3
"""
D365 API Corrector
Updates API naming to use proper D365 Commerce Runtime (CRT) / Commerce Scale Unit (CSU) operation names
"""

import json
import re
from datetime import datetime
from collections import Counter

class D365ApiCorrector:
    def __init__(self):
        # Proper D365 CRT/CSU API operation mapping
        self.d365_api_patterns = {
            # Cart Operations
            'UpdateCartLines': r'/UpdateCartLines\?',
            'AddCartLines': r'/AddCartLines\?',
            'RemoveCartLines': r'/RemoveCartLines\?',
            'GetCardPaymentAcceptPoint': r'/GetCardPaymentAcceptPoint\?',
            'RetrieveCardPaymentAcceptResult': r'/RetrieveCardPaymentAcceptResult\?',
            'UpdateLineDeliverySpecifications': r'/UpdateLineDeliverySpecifications\?',
            'Checkout': r'/Checkout\?',
            'Copy': r'/Copy\?',
            
            # Product Operations
            'GetActivePrices': r'/GetActivePrices\?',
            'GetByIds': r'/GetByIds\?',
            'GetCategoryPaths': r'/GetCategoryPaths\?',
            
            # Address & Location Operations
            'GetAddressFromZipCode': r'/GetAddressFromZipCode\?',
            'GetStateProvinces': r'/GetStateProvinces\?',
            
            # Inventory Operations
            'MFIATPInventoryDynamic': r'/ATP/MFIATPInventoryDynamic\?',
            
            # Order Operations
            'GetSalesOrderDetailsByTransactionId': r'/GetSalesOrderDetailsByTransactionId',
            
            # Email & Marketing Operations
            'MFIEmailSubscription': r'/MFIEmailSubscription\?',
            'MFIUpdateConfirmationPageStatus': r'/MFIUpdateConfirmationPageStatus\?',
            
            # External APIs (keep as is)
            'AffirmPromoAPI': r'affirm\.com/api/promos',
            'MicrosoftMapsAPI': r'atlas\.microsoft\.com/search',
            'UnbxdRecommendationAPI': r'recommendations\.unbxd\.io',
        }
        
        # Cart operations that need special handling for generic "Carts" calls
        self.cart_operation_patterns = {
            'GetCart': r'/Carts\([^)]+\)\?api-version',  # GET to /Carts(id) is GetCart operation
        }
        
    def extract_d365_operation_name(self, url):
        """Extract proper D365 operation name from URL"""
        if not url:
            return 'Unknown'
            
        # Check specific D365 operations first
        for operation_name, pattern in self.d365_api_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        # Check cart operations (GET to /Carts(id))
        for operation_name, pattern in self.cart_operation_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return operation_name
                
        # Check for D365 domain but unknown operation
        if 'dynamics.com' in url.lower():
            # Try to extract operation from path
            path_match = re.search(r'/Commerce/([^/?]+)', url)
            if path_match:
                return f"D365_{path_match.group(1)}"
            return 'D365_Unknown'
            
        # External APIs
        url_lower = url.lower()
        if 'affirm.com' in url_lower:
            return 'AffirmPromoAPI'
        elif 'atlas.microsoft.com' in url_lower:
            return 'MicrosoftMapsAPI'
        elif 'recommendations.unbxd.io' in url_lower:
            return 'UnbxdRecommendationAPI'
            
        return 'Unknown'
        
    def correct_api_classification(self, unique_apis_data):
        """Correct API classification using proper D365 naming"""
        corrected_results = {
            'total_processed': unique_apis_data['results']['total_processed'],
            'original_unique_count': unique_apis_data['results']['unique_api_count'],
            'corrected_unique_apis': {},
            'api_type_distribution': Counter(),
            'corrections_made': [],
            'timestamp': datetime.now().isoformat()
        }
        
        print("🔄 Correcting API classifications to use proper D365 operation names...")
        
        for api_key, api_data in unique_apis_data['results']['unique_apis'].items():
            # Get example URL to determine correct operation
            example_url = api_data['example_urls'][0] if api_data['example_urls'] else ""
            
            # Extract proper D365 operation name
            correct_operation = self.extract_d365_operation_name(example_url)
            
            # Create corrected API key
            domain = api_data['domain']
            base_path = api_data['base_path']
            corrected_key = f"{correct_operation}::{domain}::{base_path}"
            
            # Track corrections made
            if correct_operation != api_data['api_type']:
                corrected_results['corrections_made'].append({
                    'original': api_data['api_type'],
                    'corrected': correct_operation,
                    'url': example_url,
                    'calls': api_data['call_count']
                })
            
            # Store corrected API data
            if corrected_key not in corrected_results['corrected_unique_apis']:
                corrected_results['corrected_unique_apis'][corrected_key] = {
                    'operation_name': correct_operation,
                    'domain': domain,
                    'base_path': base_path,
                    'example_urls': api_data['example_urls'],
                    'parameter_sets': api_data['parameter_sets'],
                    'call_count': api_data['call_count'],
                    'first_seen': api_data['first_seen'],
                    'row_numbers': api_data['row_numbers'],
                    'original_api_type': api_data['api_type']
                }
            else:
                # Merge data if operation already exists (shouldn't happen with unique URLs)
                existing = corrected_results['corrected_unique_apis'][corrected_key]
                existing['call_count'] += api_data['call_count']
                existing['row_numbers'].extend(api_data['row_numbers'])
                existing['example_urls'].extend(api_data['example_urls'])
                existing['example_urls'] = existing['example_urls'][:3]  # Keep only first 3
                
            corrected_results['api_type_distribution'][correct_operation] += api_data['call_count']
            
        corrected_results['corrected_unique_count'] = len(corrected_results['corrected_unique_apis'])
        
        return corrected_results
        
    def generate_corrected_report(self, corrected_data):
        """Generate report with corrected D365 API names"""
        report = []
        
        report.append("# 🎯 D365 COMMERCE API OPERATIONS - CORRECTED NAMING")
        report.append(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"📊 Total fetchAPI calls: {corrected_data['total_processed']}")
        report.append(f"🔧 Corrections applied: {len(corrected_data['corrections_made'])}")
        report.append(f"🔍 Unique operations: {corrected_data['corrected_unique_count']}")
        report.append("")
        
        # Corrections Summary
        if corrected_data['corrections_made']:
            report.append("## 🔧 CORRECTIONS APPLIED")
            for correction in corrected_data['corrections_made']:
                report.append(f"- **{correction['original']}** → **{correction['corrected']}** ({correction['calls']} calls)")
            report.append("")
        
        # D365 Operations by Category
        report.append("## 📋 D365 COMMERCE OPERATIONS BY CATEGORY")
        
        # Categorize operations
        categories = {
            'Cart Operations': ['UpdateCartLines', 'AddCartLines', 'RemoveCartLines', 'GetCart', 'Copy', 'Checkout'],
            'Payment Operations': ['GetCardPaymentAcceptPoint', 'RetrieveCardPaymentAcceptResult'],
            'Product Operations': ['GetActivePrices', 'GetByIds', 'GetCategoryPaths'],
            'Delivery Operations': ['UpdateLineDeliverySpecifications'],
            'Location Operations': ['GetAddressFromZipCode', 'GetStateProvinces'],
            'Inventory Operations': ['MFIATPInventoryDynamic'],
            'Order Operations': ['GetSalesOrderDetailsByTransactionId'],
            'Marketing Operations': ['MFIEmailSubscription', 'MFIUpdateConfirmationPageStatus'],
            'External APIs': ['AffirmPromoAPI', 'MicrosoftMapsAPI', 'UnbxdRecommendationAPI']
        }
        
        for category, operations in categories.items():
            report.append(f"### 📌 {category}")
            
            # Find operations in this category
            category_apis = []
            for api_key, api_data in corrected_data['corrected_unique_apis'].items():
                if api_data['operation_name'] in operations:
                    category_apis.append((api_key, api_data))
                    
            # Sort by call count
            category_apis.sort(key=lambda x: x[1]['call_count'], reverse=True)
            
            for api_key, api_data in category_apis:
                operation = api_data['operation_name']
                domain = api_data['domain']
                base_path = api_data['base_path']
                calls = api_data['call_count']
                
                # Format domain display
                if 'dynamics.com' in domain:
                    domain_display = "D365 Commerce"
                else:
                    domain_display = domain
                    
                report.append(f"#### {operation}")
                report.append(f"- **Platform:** {domain_display}")
                report.append(f"- **Calls:** {calls}")
                report.append(f"- **Path:** `{base_path}`")
                
                if api_data['parameter_sets']:
                    params = ', '.join(sorted(api_data['parameter_sets'][0])) if api_data['parameter_sets'][0] else "None"
                    report.append(f"- **Parameters:** `{params}`")
                    
                if api_data['example_urls']:
                    url = api_data['example_urls'][0]
                    display_url = url if len(url) <= 120 else url[:117] + "..."
                    report.append(f"- **Example:** `{display_url}`")
                    
                report.append("")
            
            if not category_apis:
                report.append("*No operations found in this category*")
                report.append("")
        
        # Overall Distribution
        report.append("## 📊 OPERATION DISTRIBUTION")
        sorted_ops = sorted(corrected_data['api_type_distribution'].items(), 
                          key=lambda x: x[1], reverse=True)
        
        for operation, count in sorted_ops:
            percentage = (count / corrected_data['total_processed'] * 100)
            
            # Add category tag
            category_tag = ""
            for cat, ops in categories.items():
                if operation in ops:
                    category_tag = f" ({cat.split()[0]})"
                    break
                    
            report.append(f"- **{operation}**{category_tag}: {count} calls ({percentage:.1f}%)")
            
        return "\n".join(report)

def main():
    corrector = D365ApiCorrector()
    
    print("🔧 Starting D365 API Classification Correction...")
    
    # Load existing unique APIs data
    input_file = 'unique_apis_data.json'
    with open(input_file, 'r', encoding='utf-8') as f:
        unique_apis_data = json.load(f)
    
    # Correct the classifications
    corrected_data = corrector.correct_api_classification(unique_apis_data)
    
    # Generate corrected report
    report = corrector.generate_corrected_report(corrected_data)
    
    # Save corrected report
    report_file = 'D365_API_OPERATIONS_CORRECTED.md'
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    # Save corrected data
    data_file = 'd365_corrected_apis_data.json'
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(corrected_data, f, indent=2, ensure_ascii=False)
    
    print("✅ D365 API correction completed!")
    print(f"📊 Total operations: {corrected_data['corrected_unique_count']}")
    print(f"🔧 Corrections made: {len(corrected_data['corrections_made'])}")
    print(f"💾 Report saved to: {report_file}")
    print(f"💾 Data saved to: {data_file}")
    
    # Show corrections summary
    if corrected_data['corrections_made']:
        print("\n🔧 Corrections Applied:")
        for correction in corrected_data['corrections_made'][:5]:
            print(f"   {correction['original']} → {correction['corrected']} ({correction['calls']} calls)")
        if len(corrected_data['corrections_made']) > 5:
            print(f"   ... and {len(corrected_data['corrections_made']) - 5} more")
    
    # Show top operations
    print("\n🎯 Top D365 Operations:")
    sorted_ops = sorted(corrected_data['api_type_distribution'].items(), 
                      key=lambda x: x[1], reverse=True)
    for operation, count in sorted_ops[:5]:
        print(f"   📌 {operation}: {count} calls")

if __name__ == "__main__":
    main()