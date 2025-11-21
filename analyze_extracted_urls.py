#!/usr/bin/env python3
"""
URL Analysis Script for Enhanced Extraction Results
Analyzes the complete URLs extracted from fetchAPI logs
"""

import json
from urllib.parse import urlparse, parse_qs
from collections import defaultdict, Counter
import re

def analyze_extracted_urls():
    """Analyze all extracted URLs from the enhanced results"""
    
    print("🔍 ANALYZING EXTRACTED URLs FROM ENHANCED RESULTS")
    print("=" * 60)
    
    # Load the enhanced extraction results
    with open('ENHANCED_full_extraction_normalized_prefixes.json', 'r') as f:
        data = json.load(f)
    
    url_stats = {
        'total_entries': 0,
        'entries_with_urls': 0,
        'unique_domains': set(),
        'unique_paths': set(),
        'url_patterns': Counter(),
        'prefix_url_breakdown': defaultdict(lambda: defaultdict(int)),
        'query_parameters': Counter(),
        'full_urls': []
    }
    
    print(f"📊 Total entries in results: {len(data['enhanced_results'])}")
    
    for entry in data['enhanced_results']:
        url_stats['total_entries'] += 1
        
        # Check if this entry has URL data
        enhanced = entry.get('enhanced_extraction', {})
        if enhanced and enhanced.get('api_url'):
            url_stats['entries_with_urls'] += 1
            api_url = enhanced['api_url']
            prefix = enhanced.get('message_prefix', 'unknown')
            
            # Store full URL for analysis
            url_stats['full_urls'].append({
                'prefix': prefix,
                'url': api_url,
                'row_number': entry.get('row_number')
            })
            
            # Parse URL components
            try:
                parsed = urlparse(api_url)
                url_stats['unique_domains'].add(parsed.netloc)
                url_stats['unique_paths'].add(parsed.path)
                
                # Track prefix -> domain patterns
                url_stats['prefix_url_breakdown'][prefix][parsed.netloc] += 1
                
                # Track URL patterns (domain + path)
                pattern = f"{parsed.netloc}{parsed.path}"
                url_stats['url_patterns'][pattern] += 1
                
                # Track query parameters
                if parsed.query:
                    query_params = parse_qs(parsed.query)
                    for param in query_params.keys():
                        url_stats['query_parameters'][param] += 1
                        
            except Exception as e:
                print(f"⚠️  Error parsing URL: {api_url} - {e}")
    
    # Print analysis results
    print(f"\n📈 URL EXTRACTION ANALYSIS:")
    print(f"   • Total entries: {url_stats['total_entries']:,}")
    print(f"   • Entries with URLs: {url_stats['entries_with_urls']:,}")
    print(f"   • URL extraction rate: {(url_stats['entries_with_urls']/url_stats['total_entries']*100):.2f}%")
    
    print(f"\n🌐 UNIQUE DOMAINS FOUND ({len(url_stats['unique_domains'])}):")
    for domain in sorted(url_stats['unique_domains']):
        print(f"   • {domain}")
    
    print(f"\n📍 TOP URL PATTERNS:")
    for pattern, count in url_stats['url_patterns'].most_common(10):
        print(f"   • {pattern}: {count:,} requests")
    
    print(f"\n🎯 PREFIX -> DOMAIN BREAKDOWN:")
    for prefix, domains in url_stats['prefix_url_breakdown'].items():
        print(f"   {prefix}:")
        for domain, count in domains.items():
            print(f"      └─ {domain}: {count:,} requests")
    
    print(f"\n🔗 TOP QUERY PARAMETERS:")
    for param, count in url_stats['query_parameters'].most_common(15):
        print(f"   • {param}: {count:,} occurrences")
    
    # Show sample URLs by prefix
    print(f"\n📋 SAMPLE URLs BY PREFIX:")
    prefix_samples = defaultdict(list)
    for url_data in url_stats['full_urls'][:100]:  # Sample first 100
        prefix = url_data['prefix']
        if len(prefix_samples[prefix]) < 3:
            prefix_samples[prefix].append(url_data['url'])
    
    for prefix, urls in prefix_samples.items():
        print(f"\n   {prefix}:")
        for url in urls:
            print(f"      • {url}")
    
    # Export URL list for further analysis
    url_export = {
        'analysis_timestamp': data['summary']['extraction_timestamp'],
        'total_urls_extracted': url_stats['entries_with_urls'],
        'unique_domains': list(url_stats['unique_domains']),
        'all_extracted_urls': url_stats['full_urls']
    }
    
    with open('extracted_urls_analysis.json', 'w') as f:
        json.dump(url_export, f, indent=2)
    
    print(f"\n💾 Detailed URL analysis saved to: extracted_urls_analysis.json")
    print(f"🎯 SUCCESS: Analyzed {url_stats['entries_with_urls']:,} complete URLs from enhanced extraction!")

if __name__ == "__main__":
    analyze_extracted_urls()