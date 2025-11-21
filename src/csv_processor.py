#!/usr/bin/env python3
import csv
import json
import sys
from simple_dynamic_parser import SimpleDynamicLogParser

def process_csv_with_dynamic_parser(csv_path: str, output_path: str, max_rows: int = None):
    """Process CSV logs with the dynamic regex library system"""
    
    parser = SimpleDynamicLogParser()
    results = []
    
    print(f"📂 Processing CSV: {csv_path}")
    print(f"📄 Output: {output_path}")
    if max_rows:
        print(f"🔢 Max rows: {max_rows}")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for i, row in enumerate(reader):
            if max_rows and i >= max_rows:
                print(f"\n🛑 Stopping at {max_rows} rows as requested")
                break
                
            message = row.get('Message', '')
            if not message.strip():
                continue
                
            print(f"\n📋 Row {i+1}: Processing...")
            
            # Parse the message using our dynamic system
            parse_result = parser.parse_message(message)
            
            # Build result record
            result_record = {
                'row_number': i + 1,
                'original_data': {k: v for k, v in row.items() if k != 'Message'},
                'original_message': message,
                'parsing_result': parse_result,
                'success': 'extracted' in parse_result
            }
            
            results.append(result_record)
            
            if 'extracted' in parse_result:
                print(f"✅ Row {i+1}: SUCCESS")
                print(f"   Rule used: {parse_result.get('rule_used', 'unknown')}")
            else:
                print(f"❌ Row {i+1}: FAILED")
                print(f"   Error: {parse_result.get('error', 'Unknown error')}")
    
    # Save results
    summary = {
        'total_rows_processed': len(results),
        'successful_extractions': len([r for r in results if r['success']]),
        'failed_extractions': len([r for r in results if not r['success']]),
        'regex_library_size': len(parser.rules)
    }
    
    output_data = {
        'summary': summary,
        'results': results
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print("\n📊 SUMMARY:")
    print(f"   Total rows: {summary['total_rows_processed']}")
    print(f"   Successful: {summary['successful_extractions']}")
    print(f"   Failed: {summary['failed_extractions']}")
    print(f"   Success rate: {(summary['successful_extractions']/summary['total_rows_processed']*100):.1f}%")
    print(f"   Regex library size: {summary['regex_library_size']} rules")
    print(f"   Results saved to: {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python src/csv_processor.py <csv_file> <output_file> [max_rows]")
        print("Example: python src/csv_processor.py test_20_rows.csv results.json 20")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    output_file = sys.argv[2]
    max_rows = int(sys.argv[3]) if len(sys.argv) > 3 else None
    
    process_csv_with_dynamic_parser(csv_file, output_file, max_rows)