#!/usr/bin/env python3
"""
Test data quality tracking for missing and empty fields
"""
import sys
sys.path.append('src')
import time
from dynamic_log_parser import DynamicLogParser

def test_data_quality_tracking():
    """Test the data quality tracking functionality"""
    
    # Test messages with various data quality issues
    test_messages = [
        # Good quality - all fields present
        "fetchAPI https://api.example.com/users { userId: 123 } { user: 'John' } 250.15 { session: 'abc123' }",
        
        # Empty cookies field  
        "fetchAPI https://api.example.com/orders { orderId: 456 } { status: 'pending' } 150.75 {}",
        
        # Empty request and response
        "fetchAPI https://api.example.com/health {} {} 50.25 {}",
        
        # Different pattern (should not match existing rules)
        "apiLog POST /users 201 success 125.50"
    ]
    
    parser = DynamicLogParser(llm_model="qwen2.5:7b-instruct")
    
    print("="*80)
    print("🔍 DATA QUALITY TRACKING TEST")
    print("="*80)
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n📋 Test {i}: {message}")
        print("-" * 80)
        
        result = parser.parse_message(message)
        
        if result.get("fields"):
            print("✅ Fields extracted successfully")
            
            # Show field quality analysis
            quality = result.get("field_quality", {})
            if quality:
                print(f"📊 Data Quality Score: {quality.get('data_quality_score', 0):.1f}%")
                
                if quality.get("missing_fields"):
                    print(f"❌ Missing fields: {quality['missing_fields']}")
                
                if quality.get("empty_fields"):
                    print("⚠️  Empty fields detected:")
                    for empty_field in quality['empty_fields']:
                        print(f"   - {empty_field['field']}: '{empty_field['value']}'")
                
                if quality.get("field_issues"):
                    print("🔍 Field issues detected:")
                    for issue in quality['field_issues']:
                        print(f"   - {issue['field']}: {issue['issue_type']} (value: '{issue['value']}')")
            
        else:
            print("❌ No fields extracted")
            print(f"   Error: {result.get('error', 'Unknown')}")
        
        time.sleep(1)
    
    print(f"\n📚 Rules in library: {len(parser.rules)}")
    return True

if __name__ == "__main__":
    test_data_quality_tracking()