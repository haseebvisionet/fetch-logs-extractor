#!/usr/bin/env python3
"""
Full-Scale Enhanced Extraction with Missing Flags Analysis
Processes complete fetchAPI logs with comprehensive missing data detection
"""

import json
import csv
from enhanced_fetchapi_parser_with_missing_flags import EnhancedFetchAPIParserWithMissingFlags
from datetime import datetime
from collections import defaultdict, Counter

def run_full_extraction_with_missing_flags():
    """Run enhanced extraction with missing flags on full dataset"""
    
    print("🚀 STARTING FULL-SCALE EXTRACTION WITH MISSING FLAGS ANALYSIS")
    print("🎯 Target: Process all logs with comprehensive data quality monitoring")
    print("=" * 80)
    
    # Initialize parser and statistics
    parser = EnhancedFetchAPIParserWithMissingFlags()
    
    stats = {
        'total_rows': 0,
        'successful_extractions': 0,
        'failed_extractions': 0,
        'missing_flags_summary': {
            'prefix_missing_count': 0,
            'url_missing_count': 0,
            'request_data_missing_count': 0,
            'response_data_missing_count': 0,
            'duration_missing_count': 0,
            'cookies_missing_count': 0,
            'critical_failures': 0
        },
        'data_quality_alerts': Counter(),
        'completeness_scores': [],
        'prefix_variations': Counter(),
        'missing_patterns': Counter()
    }
    
    results = []
    
    # Process CSV file
    csv_file = 'fetchapi_logs.csv'
    print(f"📊 Opening full CSV file: {csv_file}")
    
    with open(csv_file, 'r', newline='', encoding='utf-8') as file:
        csv_reader = csv.DictReader(file)
        
        for row_num, row in enumerate(csv_reader, start=1):
            stats['total_rows'] += 1
            
            # Progress indicator
            if row_num % 5000 == 0:
                print(f"📋 Processing row {row_num}...")
            
            message = row.get('Message', '')
            
            if not message:
                # Empty message - critical missing data
                result = {
                    'row_number': row_num,
                    'original_csv_data': row,
                    'original_message': '',
                    'enhanced_extraction': {
                        'error': 'Empty message field'
                    },
                    'missing_data_flags': {
                        'prefix_missing': True,
                        'url_missing': True,
                        'request_data_missing': True,
                        'response_data_missing': True,
                        'duration_missing_count': True,
                        'cookies_missing': True,
                        'critical_failure': True,
                        'data_quality_alert': 'CRITICAL - Empty message field',
                        'data_completeness_score': 0.0,
                        'missing_components': ['message_prefix', 'api_url', 'request_data', 'response_data', 'duration', 'cookies']
                    }
                }
                stats['failed_extractions'] += 1
                stats['missing_flags_summary']['critical_failures'] += 1
            else:
                # Parse the message
                extraction_result = parser.parse_message(message)
                
                result = {
                    'row_number': row_num,
                    'original_csv_data': row,
                    'original_message': message,
                    'enhanced_extraction': extraction_result
                }
                
                # Update statistics based on extraction results
                if extraction_result.get('error'):
                    stats['failed_extractions'] += 1
                else:
                    stats['successful_extractions'] += 1
                
                # Track missing flags statistics
                missing_flags = extraction_result.get('missing_data_flags', {})
                
                if missing_flags.get('prefix_missing'):
                    stats['missing_flags_summary']['prefix_missing_count'] += 1
                if missing_flags.get('url_missing'):
                    stats['missing_flags_summary']['url_missing_count'] += 1
                if missing_flags.get('request_data_missing'):
                    stats['missing_flags_summary']['request_data_missing_count'] += 1
                if missing_flags.get('response_data_missing'):
                    stats['missing_flags_summary']['response_data_missing_count'] += 1
                if missing_flags.get('duration_missing'):
                    stats['missing_flags_summary']['duration_missing_count'] += 1
                if missing_flags.get('cookies_missing'):
                    stats['missing_flags_summary']['cookies_missing_count'] += 1
                if missing_flags.get('critical_failure'):
                    stats['missing_flags_summary']['critical_failures'] += 1
                
                # Track data quality alerts
                quality_alert = missing_flags.get('data_quality_alert', 'None')
                stats['data_quality_alerts'][quality_alert] += 1
                
                # Track completeness scores
                completeness = missing_flags.get('data_completeness_score', 0.0)
                stats['completeness_scores'].append(completeness)
                
                # Track prefix variations
                prefix = extraction_result.get('message_prefix')
                if prefix:
                    stats['prefix_variations'][prefix] += 1
                
                # Track missing patterns
                missing_components = missing_flags.get('missing_components', [])
                if missing_components:
                    pattern = '+'.join(sorted(missing_components))
                    stats['missing_patterns'][pattern] += 1
            
            results.append(result)
    
    # Calculate final statistics
    success_rate = (stats['successful_extractions'] / stats['total_rows']) * 100 if stats['total_rows'] > 0 else 0
    avg_completeness = sum(stats['completeness_scores']) / len(stats['completeness_scores']) if stats['completeness_scores'] else 0
    
    # Create comprehensive summary
    extraction_summary = {
        'extraction_timestamp': datetime.now().isoformat(),
        'parser_type': 'enhanced_semantic_parser_with_missing_flags',
        'total_rows_processed': stats['total_rows'],
        'successful_extractions': stats['successful_extractions'],
        'failed_extractions': stats['failed_extractions'],
        'success_rate_percent': round(success_rate, 2),
        'average_data_completeness': round(avg_completeness, 2),
        'missing_data_analysis': {
            'prefix_missing_count': stats['missing_flags_summary']['prefix_missing_count'],
            'url_missing_count': stats['missing_flags_summary']['url_missing_count'],
            'request_data_missing_count': stats['missing_flags_summary']['request_data_missing_count'],
            'response_data_missing_count': stats['missing_flags_summary']['response_data_missing_count'],
            'duration_missing_count': stats['missing_flags_summary']['duration_missing_count'],
            'cookies_missing_count': stats['missing_flags_summary']['cookies_missing_count'],
            'critical_failures': stats['missing_flags_summary']['critical_failures']
        },
        'data_quality_distribution': dict(stats['data_quality_alerts']),
        'prefix_variations': dict(stats['prefix_variations']),
        'top_missing_patterns': dict(stats['missing_patterns'].most_common(10))
    }
    
    # Save results
    output_data = {
        'summary': extraction_summary,
        'enhanced_results_with_missing_flags': results
    }
    
    output_file = 'ENHANCED_extraction_with_missing_flags.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    # Print comprehensive report
    print("\n" + "=" * 80)
    print("📊 ENHANCED EXTRACTION WITH MISSING FLAGS COMPLETE!")
    print("=" * 80)
    print(f"✅ Total rows: {stats['total_rows']:,}")
    print(f"✅ Successful: {stats['successful_extractions']:,}")
    print(f"❌ Failed: {stats['failed_extractions']:,}")
    print(f"📈 Success rate: {success_rate:.1f}%")
    print(f"📊 Average data completeness: {avg_completeness:.1f}%")
    
    print(f"\n🚨 MISSING DATA ANALYSIS:")
    print(f"   • Prefix missing: {stats['missing_flags_summary']['prefix_missing_count']:,} logs")
    print(f"   • URL missing: {stats['missing_flags_summary']['url_missing_count']:,} logs")
    print(f"   • Request data missing: {stats['missing_flags_summary']['request_data_missing_count']:,} logs")
    print(f"   • Response data missing: {stats['missing_flags_summary']['response_data_missing_count']:,} logs")
    print(f"   • Duration missing: {stats['missing_flags_summary']['duration_missing_count']:,} logs")
    print(f"   • Cookies missing: {stats['missing_flags_summary']['cookies_missing_count']:,} logs")
    print(f"   • Critical failures: {stats['missing_flags_summary']['critical_failures']:,} logs")
    
    print(f"\n📈 DATA QUALITY DISTRIBUTION:")
    for alert_level, count in stats['data_quality_alerts'].most_common():
        percentage = (count / stats['total_rows']) * 100
        print(f"   • {alert_level}: {count:,} logs ({percentage:.1f}%)")
    
    print(f"\n🎯 PREFIX VARIATIONS FOUND:")
    for prefix, count in stats['prefix_variations'].items():
        percentage = (count / stats['total_rows']) * 100
        print(f"   • '{prefix}': {count:,} logs ({percentage:.2f}%)")
    
    print(f"\n⚠️  TOP MISSING DATA PATTERNS:")
    for pattern, count in stats['missing_patterns'].most_common(5):
        percentage = (count / stats['total_rows']) * 100
        print(f"   • {pattern}: {count:,} logs ({percentage:.1f}%)")
    
    print(f"\n💾 Results saved to: {output_file}")
    print(f"🎯 SUCCESS: Enhanced extraction with missing flags analysis complete!")

if __name__ == "__main__":
    run_full_extraction_with_missing_flags()