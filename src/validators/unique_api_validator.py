#!/usr/bin/env python3
"""
Unique API Validator
Extracts unique APIs from fetchAPI logs and validates standardization of uniqueness
"""

import csv
import json
import re
from datetime import datetime
from collections import Counter, defaultdict
import urllib.parse
import os

class UniqueAPIValidator:
    def __init__(self):
        self.api_patterns = {
            'GetCardPaymentAcceptPoint': r'/GetCardPaymentAcceptPoint\?',
            'CartUpdateLines': r'/UpdateCartLines\?',
            'CartGetDetails': r'/Carts\([^)]+\)\?api-version',
            'CartAddLines': r'/AddCartLines\?',
            'CartUpdateDelivery': r'/UpdateLineDeliverySpecifications\?',
            'CartCopy': r'/Copy\?api-version',
            'MFIATPInventoryDynamic': r'/ATP/MFIATPInventoryDynamic\?',
            'RetrieveCardPaymentAcceptResult': r'/RetrieveCardPaymentAcceptResult\?',
            'GetAddressFromZipCode': r'/GetAddressFromZipCode\?',
            'GetStateProvinces': r'/GetStateProvinces\?',
            'GetActivePrices': r'/GetActivePrices\?',
            'AffirmPromoAPI': r'affirm\.com/api/promos',
            'MicrosoftMapsAPI': r'atlas\.microsoft\.com/search',
        }
        
        # Storage for analysis
        self.unique_apis = {}
        self.api_variants = defaultdict(set)
        self.api_parameters = defaultdict(set)
        self.api_domains = defaultdict(set)
        self.api_paths = defaultdict(set)
        
    def extract_url_from_message(self, message):
        """Extract URL from fetchAPI message"""
        if not message or 'fetchAPI' not in message:
            return None
            
        pattern = r'fetchAPI\s+([^\s]+)'
        match = re.search(pattern, message)
        if match:
            return match.group(1)
        return None
        
    def standardize_api_classification(self, url):
        """
        Standardize API classification and extract components
        Returns: (api_type, domain, base_path, parameters, full_url)
        """
        if not url:
            return None, None, None, None, url
            
        try:
            parsed = urllib.parse.urlparse(url)
            domain = parsed.netloc.lower()
            path = parsed.path
            query = parsed.query
            
            # Extract base path (remove dynamic segments)
            base_path = self.extract_base_path(path)
            
            # Classify API type
            api_type = self.classify_api_type(url)
            
            # Extract parameters
            parameters = self.extract_parameters(query)
            
            return api_type, domain, base_path, parameters, url
            
        except Exception:
            return 'ParseError', None, None, None, url
            
    def extract_base_path(self, path):
        """Extract base path removing dynamic segments"""
        if not path:
            return ""
            
        # Remove GUIDs, IDs, and dynamic segments
        base_path = re.sub(r'\([^)]+\)', '(ID)', path)  # Replace (guid) with (ID)
        base_path = re.sub(r'/[0-9a-f-]{20,}', '/ID', base_path)  # Long IDs
        base_path = re.sub(r'/\d+', '/NUM', base_path)  # Numbers
        
        return base_path
        
    def classify_api_type(self, url):
        """Classify API type from URL using patterns"""
        for api_type, pattern in self.api_patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return api_type
                
        # Additional domain-based classification
        url_lower = url.lower()
        if 'dynamics.com' in url_lower:
            return 'DynamicsCommerce'
        elif 'affirm.com' in url_lower:
            return 'AffirmPromoAPI'
        elif 'atlas.microsoft.com' in url_lower:
            return 'MicrosoftMapsAPI'
        elif 'bing.com' in url_lower:
            return 'BingAPI'
        elif 'graph.microsoft.com' in url_lower:
            return 'MicrosoftGraphAPI'
            
        return 'Unknown'
        
    def extract_parameters(self, query_string):
        """Extract parameter names from query string"""
        if not query_string:
            return set()
            
        params = urllib.parse.parse_qs(query_string)
        return set(params.keys())
        
    def process_csv_file(self, csv_file_path):
        """Process CSV file and extract unique APIs"""
        total_processed = 0
        api_count = Counter()
        
        print(f"📁 Processing {csv_file_path}...")
        
        with open(csv_file_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row_num, row in enumerate(reader, 1):
                message = row.get('Message', '')
                
                if 'fetchAPI' not in message:
                    continue
                    
                url = self.extract_url_from_message(message)
                if not url:
                    continue
                    
                # Standardize and classify
                api_type, domain, base_path, parameters, full_url = self.standardize_api_classification(url)
                
                if api_type:
                    # Store unique API information
                    api_key = f"{api_type}::{domain}::{base_path}"
                    
                    if api_key not in self.unique_apis:
                        self.unique_apis[api_key] = {
                            'api_type': api_type,
                            'domain': domain,
                            'base_path': base_path,
                            'example_urls': [],
                            'parameter_sets': [],
                            'call_count': 0,
                            'first_seen': row.get('timestamp', ''),
                            'row_numbers': []
                        }
                    
                    # Update API data
                    api_data = self.unique_apis[api_key]
                    api_data['call_count'] += 1
                    api_data['row_numbers'].append(row_num)
                    
                    # Store example URLs (limit to 3)
                    if len(api_data['example_urls']) < 3:
                        api_data['example_urls'].append(full_url)
                    
                    # Store unique parameter sets
                    if parameters and len(api_data['parameter_sets']) < 5:
                        param_tuple = tuple(sorted(parameters))
                        if param_tuple not in api_data['parameter_sets']:
                            api_data['parameter_sets'].append(param_tuple)
                    
                    # Track variants
                    self.api_variants[api_type].add(full_url)
                    self.api_parameters[api_type].update(parameters)
                    self.api_domains[api_type].add(domain)
                    self.api_paths[api_type].add(base_path)
                    
                    api_count[api_type] += 1
                    total_processed += 1
                    
                if total_processed % 500 == 0:
                    print(f"📈 Processed {total_processed} fetchAPI calls...")
                    
        return {
            'total_processed': total_processed,
            'unique_api_count': len(self.unique_apis),
            'api_type_distribution': dict(api_count),
            'unique_apis': dict(self.unique_apis)
        }
        
    def validate_uniqueness_standardization(self):
        """Validate if uniqueness classification is standardized"""
        validation_results = {
            'standardization_score': 0,
            'issues': [],
            'recommendations': [],
            'api_type_analysis': {}
        }
        
        total_score = 0
        max_score = 0
        
        print("\n🔍 Validating uniqueness standardization...")
        
        for api_type in self.api_variants.keys():
            analysis = {
                'variant_count': len(self.api_variants[api_type]),
                'domain_count': len(self.api_domains[api_type]),
                'path_count': len(self.api_paths[api_type]),
                'parameter_diversity': len(self.api_parameters[api_type]),
                'standardization_issues': []
            }
            
            # Check for standardization issues
            
            # 1. Multiple domains for same API type
            if len(self.api_domains[api_type]) > 1:
                analysis['standardization_issues'].append(
                    f"Multiple domains: {list(self.api_domains[api_type])}"
                )
                total_score += 0
            else:
                total_score += 1
            max_score += 1
            
            # 2. Too many path variants (could indicate over-classification)
            if len(self.api_paths[api_type]) > 3:
                analysis['standardization_issues'].append(
                    f"Too many path variants ({len(self.api_paths[api_type])}): {list(self.api_paths[api_type])[:3]}..."
                )
                total_score += 0
            else:
                total_score += 1
            max_score += 1
            
            # 3. Check parameter consistency
            if len(self.api_parameters[api_type]) > 10:
                analysis['standardization_issues'].append(
                    f"High parameter diversity ({len(self.api_parameters[api_type])} unique params)"
                )
                total_score += 0.5
            else:
                total_score += 1
            max_score += 1
            
            validation_results['api_type_analysis'][api_type] = analysis
            
        # Calculate overall standardization score
        validation_results['standardization_score'] = (total_score / max_score * 100) if max_score > 0 else 0
        
        # Generate recommendations
        if validation_results['standardization_score'] < 70:
            validation_results['recommendations'].append(
                "Consider refining API classification patterns for better standardization"
            )
        if validation_results['standardization_score'] < 50:
            validation_results['recommendations'].append(
                "Review API grouping logic - too much fragmentation detected"
            )
            
        return validation_results
        
    def generate_unique_api_report(self, results, validation):
        """Generate comprehensive unique API report"""
        report = []
        
        report.append("# 🎯 UNIQUE API ANALYSIS & VALIDATION REPORT")
        report.append(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"📊 Total fetchAPI calls processed: {results['total_processed']}")
        report.append(f"🔍 Unique APIs identified: {results['unique_api_count']}")
        report.append(f"📈 Standardization Score: {validation['standardization_score']:.1f}%")
        report.append("")
        
        # Validation Summary
        report.append("## 📋 STANDARDIZATION VALIDATION")
        report.append(f"**Score: {validation['standardization_score']:.1f}/100**")
        if validation['recommendations']:
            report.append("### 💡 Recommendations:")
            for rec in validation['recommendations']:
                report.append(f"- {rec}")
        report.append("")
        
        # Unique APIs by Type
        report.append("## 🎯 UNIQUE APIS BY TYPE")
        
        # Sort APIs by call count
        sorted_apis = sorted(results['unique_apis'].items(), 
                           key=lambda x: x[1]['call_count'], reverse=True)
        
        current_type = None
        for api_key, api_data in sorted_apis:
            api_type = api_data['api_type']
            
            if api_type != current_type:
                current_type = api_type
                report.append(f"### 📌 {api_type}")
                
                # Add validation info for this type
                if api_type in validation['api_type_analysis']:
                    val_info = validation['api_type_analysis'][api_type]
                    report.append(f"- **Domains:** {val_info['domain_count']}")
                    report.append(f"- **Path variants:** {val_info['path_count']}")
                    report.append(f"- **Parameter diversity:** {val_info['parameter_diversity']}")
                    if val_info['standardization_issues']:
                        report.append("- **⚠️ Issues:**")
                        for issue in val_info['standardization_issues']:
                            report.append(f"  - {issue}")
                report.append("")
            
            # API details
            report.append(f"#### {api_data['domain']}{api_data['base_path']}")
            report.append(f"- **Calls:** {api_data['call_count']}")
            report.append(f"- **Domain:** `{api_data['domain']}`")
            report.append(f"- **Base Path:** `{api_data['base_path']}`")
            
            if api_data['parameter_sets']:
                report.append("- **Parameter Sets:**")
                for i, param_set in enumerate(api_data['parameter_sets'][:3], 1):
                    params_str = ', '.join(sorted(param_set)) if param_set else "No parameters"
                    report.append(f"  {i}. `{params_str}`")
                    
            if api_data['example_urls']:
                report.append("- **Example URLs:**")
                for i, url in enumerate(api_data['example_urls'], 1):
                    # Truncate long URLs
                    display_url = url if len(url) <= 100 else url[:97] + "..."
                    report.append(f"  {i}. `{display_url}`")
                    
            report.append("")
        
        # API Type Distribution
        report.append("## 📊 API TYPE DISTRIBUTION")
        for api_type, count in sorted(results['api_type_distribution'].items(), 
                                    key=lambda x: x[1], reverse=True):
            percentage = (count / results['total_processed'] * 100)
            report.append(f"- **{api_type}:** {count} calls ({percentage:.1f}%)")
            
        report.append("")
        
        # Detailed Validation Results
        report.append("## 🔍 DETAILED VALIDATION ANALYSIS")
        for api_type, analysis in validation['api_type_analysis'].items():
            report.append(f"### {api_type}")
            report.append(f"- Unique URL variants: {analysis['variant_count']}")
            report.append(f"- Domains: {analysis['domain_count']}")
            report.append(f"- Path patterns: {analysis['path_count']}")
            report.append(f"- Parameter diversity: {analysis['parameter_diversity']}")
            
            if analysis['standardization_issues']:
                report.append("- **Issues:**")
                for issue in analysis['standardization_issues']:
                    report.append(f"  - {issue}")
            else:
                report.append("- ✅ **No standardization issues detected**")
            report.append("")
            
        return "\n".join(report)

def main():
    validator = UniqueAPIValidator()
    
    print("🎯 Starting Unique API Analysis & Validation...")
    
    # Check for CSV file
    csv_file = 'fetchapi_logs_sample.csv'
    if not os.path.exists(csv_file):
        print(f"❌ CSV file {csv_file} not found!")
        return
        
    # Process the CSV file
    results = validator.process_csv_file(csv_file)
    
    # Validate standardization
    validation = validator.validate_uniqueness_standardization()
    
    # Generate comprehensive report
    report = validator.generate_unique_api_report(results, validation)
    
    # Save results
    output_file = 'UNIQUE_APIs_VALIDATED.md'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    # Save raw data
    data_file = 'unique_apis_data.json'
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump({
            'results': results,
            'validation': validation,
            'timestamp': datetime.now().isoformat()
        }, f, indent=2, ensure_ascii=False)
    
    print("✅ Unique API analysis completed!")
    print(f"📊 Total fetchAPI calls: {results['total_processed']}")
    print(f"🔍 Unique APIs found: {results['unique_api_count']}")
    print(f"📈 Standardization Score: {validation['standardization_score']:.1f}%")
    print(f"💾 Report saved to: {output_file}")
    print(f"💾 Raw data saved to: {data_file}")
    
    # Show quick summary
    print("\n🎯 Top API Types:")
    for api_type, count in sorted(results['api_type_distribution'].items(), 
                                key=lambda x: x[1], reverse=True)[:5]:
        print(f"   📌 {api_type}: {count} calls")
        
    print("\n📋 Validation Summary:")
    print(f"   📈 Standardization Score: {validation['standardization_score']:.1f}%")
    if validation['recommendations']:
        print("   💡 Recommendations:")
        for rec in validation['recommendations']:
            print(f"      - {rec}")

if __name__ == "__main__":
    main()