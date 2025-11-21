#!/usr/bin/env python3
import sys
sys.path.append('src')
from dynamic_log_parser import DynamicLogParser

# Test with a simple message first
test_message = "fetchAPI https://sandbox.affirm.com/api/promos/v2/SAH10A4RHW3XX9O8?amount=201016 { promo: { ala: 'Starting at $182/mo' } } 503.30 { headers: { ecid: 'e3ca60459163cba18853113eb129401951c8ab' }, cookies: { zip_code: '77025' } }"

parser = DynamicLogParser(llm_model="llama3.1:8b")
result = parser.parse_message(test_message)
print("Result:", result)