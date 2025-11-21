#!/usr/bin/env python3
"""
Debug parser response format
"""

import pandas as pd
from enhanced_response_parser_with_missing_flags import EnhancedFetchAPIResponseParser

# Load a sample message
df = pd.read_csv('fetchapi_logs.csv')
message = df.iloc[0]['Message']

# Test parser
parser = EnhancedFetchAPIResponseParser()
result = parser.parse_message_for_response(message)

print("Sample message:")
print(message[:200] + "...")
print("\nParser result:")
print(result)
print("\nParser result keys:")
print(list(result.keys()) if isinstance(result, dict) else type(result))