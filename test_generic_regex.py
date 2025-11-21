#!/usr/bin/env python3
import sys
sys.path.append('src')
from dynamic_log_parser import DynamicLogParser

# Test with the problematic sandbox URL
test_message = "fetchAPI https://sandbox.affirm.com/api/promos/v2/SAH10A4RHW3XX9O8?amount=201016 { promo: { ala: 'Starting at $182/mo' } } 503.30 { headers: { ecid: 'e3ca60459163cba18853113eb129401951c8ab' }, cookies: { zip_code: '77025' } }"

print("="*80)
print("Testing Improved Generic Regex Generation")
print("="*80)
print(f"Test message: {test_message[:80]}...")

parser = DynamicLogParser(llm_model="qwen2.5:7b-instruct")
result = parser.parse_message(test_message)

print(f"\nResult: {result}")

if result.get("fields"):
    print("\n✅ SUCCESS: Generated regex and extracted fields!")
    print("Fields extracted:")
    for key, value in result["fields"].items():
        print(f"  {key}: {value}")
        
    # Check if the generated regex is generic
    rule_used = result.get("rule_used", "")
    if "sandbox.affirm.com" in rule_used:
        print("\n❌ ISSUE: Regex is still too specific (contains sandbox.affirm.com)")
    else:
        print("\n✅ SUCCESS: Regex appears to be generic!")
        
else:
    print("\n❌ ISSUE: No fields extracted")