#!/usr/bin/env python3
import csv
from comprehensive_parser_test import ComprehensiveFetchAPIParser

def process_full_extraction_corrected():
    """
    Process the full CSV with the comprehensive parser to get ALL data
    """
    parser = ComprehensiveFetchAPIParser()
    results = []
    
    print("🚀 Starting COMPREHENSIVE extraction of ALL data...")
    
    with open('fetchapi_logs_sample.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for i, row in enumerate(reader, 1):
            message = row.get('Message', '')
            if not message.strip():
                continue
                
            print(f"📋 Processing row {i}...")
            
            # Use comprehensive parser
            extraction_result = parser.parse_message(message)
            
            # Build complete result
            result_record = {
                'row_number': i,
                'original_csv_data': {k: v for k, v in row.items() if k != 'Message'},
                'original_message': message,
                'comprehensive_extraction': extraction_result,
                'success': 'error' not in extraction_result
            }
            
            results.append(result_record)
            
            if extraction_result.get('error'):
                print(f"❌ Row {i}: {extraction_result['error']}")
            else:
                print(f"✅ Row {i}: SUCCESS - Extracted {extraction_result.get('components_found', 0)} components")
    
    # Save comprehensive results
    import json
    
    summary = {
        'total_rows_processed': len(results),
        'successful_extractions': len([r for r in results if r['success']]),
        'failed_extractions': len([r for r in results if not r['success']]),
        'parser_type': 'comprehensive_semantic_parser'
    }
    
    final_output = {
        'summary': summary,
        'comprehensive_results': results
    }
    
    with open('COMPREHENSIVE_extraction_results.json', 'w', encoding='utf-8') as f:
        json.dump(final_output, f, indent=2, ensure_ascii=False)
    
    print(f"\n📊 COMPREHENSIVE EXTRACTION COMPLETE!")
    print(f"   Total rows: {summary['total_rows_processed']}")
    print(f"   Successful: {summary['successful_extractions']}")
    print(f"   Failed: {summary['failed_extractions']}")
    print(f"   Success rate: {(summary['successful_extractions']/summary['total_rows_processed']*100):.1f}%")
    print(f"   🎯 COMPREHENSIVE results saved to: COMPREHENSIVE_extraction_results.json")
    
    return summary

if __name__ == "__main__":
    process_full_extraction_corrected()