#!/usr/bin/env python3
import sys
sys.path.append('src')
from dynamic_log_parser import DynamicLogParser

# Test messages of same pattern
test_message_1 = "fetchAPI https://sandbox.affirm.com/api/promos/v2/SAH10A4RHW3XX9O8?amount=201016 { promo: { ala: 'Starting at $182/mo' } } 503.30 { headers: { ecid: 'e3ca60459163cba18853113eb129401951c8ab' }, cookies: { zip_code: '77025' } }"

test_message_2 = "fetchAPI https://api.example.com/users/123 { userId: 123 } { user: { name: 'John', status: 'active' } } 250.15 { sessionId: 'xyz789', auth: 'bearer_token' }"

print("="*80)
print("Testing Dynamic Regex Library Building")
print("="*80)

parser = DynamicLogParser(llm_model="qwen2.5:7b-instruct")

print("\n1. First message - should generate new rule:")
print(f"Message: {test_message_1[:80]}...")
result1 = parser.parse_message(test_message_1)
print(f"Result: {result1}")

print("\n2. Second similar message - should use existing rule:")
print(f"Message: {test_message_2[:80]}...")
result2 = parser.parse_message(test_message_2)
print(f"Result: {result2}")

print("\n3. Check if rule was reused:")
if result2.get("fields"):
    print("✅ SUCCESS: Rule was applied and extracted fields!")
    print("Fields extracted:")
    for key, value in result2["fields"].items():
        print(f"  {key}: {value}")
else:
    print("❌ ISSUE: Rule was not applied")