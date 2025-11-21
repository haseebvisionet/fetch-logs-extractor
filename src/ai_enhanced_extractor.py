"""
ai_enhanced_extractor.py

Universal AI-Enhanced Extractor for Datadog/FetchAPI Logs
- Parses CSV columns and Message field
- Optionally enriches extraction with LLM (Ollama)
"""

import json
import re
import subprocess
from datetime import datetime
from typing import Dict, Any, Optional

class AIEnhancedExtractor:
    def __init__(self, llm_model: str = "llama3", llm_timeout: int = 60):
        self.llm_model = llm_model
        self.llm_timeout = llm_timeout

    def extract_from_row(self, row: Dict[str, Any], enrich_with_llm: bool = False) -> Dict[str, Any]:
        print("  [extract_from_row] Start")
        extracted = self._extract_csv_columns(row)
        print("  [extract_from_row] After _extract_csv_columns")
        message = row.get("Message", "")
        # Always use LLM to extract message fields if requested
        if enrich_with_llm:
            print("  [extract_from_row] Before _llm_message_parse")
            llm_message_fields = self._llm_message_parse(message)
            print("  [extract_from_row] After _llm_message_parse")
            extracted.update(llm_message_fields)
        else:
            extracted["message_extracted"] = self._extract_message(message)
        extracted["extraction_timestamp"] = datetime.now().isoformat()
        print("  [extract_from_row] End")
        return extracted
    def _llm_message_parse(self, message: str) -> Dict[str, Any]:
        """
        Use LLM to extract:
        - fetchAPI status (string: fetchAPI, fetchAPI 400, fetchAPI failed)
        - full URL
        - request payload
        - cookies (as object)
        """
        prompt = (
            "You are a log parsing AI. Given the following log message, extract:\n"
            "- fetchapi_status: one of 'fetchAPI', 'fetchAPI 400', 'fetchAPI failed', or None\n"
            "- full_url: the full URL after fetchAPI\n"
            "- request_payload: the request payload (JSON or object) if present\n"
            "- cookies: a dictionary of cookies if present\n"
            "Return a single JSON object with these fields.\n\n"
            f"Log message:\n{message}\n"
        )
        try:
            # Use subprocess with arguments, not shell, and robust timeout
            result = subprocess.run(
                ["ollama", "run", self.llm_model],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=self.llm_timeout,
                check=False
            )
            if result.returncode != 0:
                return {"llm_error": f"Ollama failed: {result.stderr.strip()}"}
            raw_output = result.stdout.strip()
        except subprocess.TimeoutExpired:
            return {"llm_error": "Ollama call timed out"}
        except Exception as e:
            return {"llm_error": f"Ollama call failed: {str(e)}"}
        json_text = self._extract_json_from_output(raw_output)
        if not json_text:
            return {"llm_error": "No JSON found in LLM output", "raw_output": raw_output}
        try:
            fields = json.loads(json_text)
        except Exception as e:
            return {"llm_error": f"JSON parse error: {str(e)}", "json_text": json_text, "raw_output": raw_output}
        return fields

    def _extract_csv_columns(self, row: Dict[str, Any]) -> Dict[str, Any]:
        print("    [_extract_csv_columns] Start")
        result = {
            "timestamp": row.get("Date") or row.get("Timestamp"),
            "host": row.get("Host"),
            "service": row.get("Service"),
            "duration": self._normalize_duration(row.get("Duration")),
            "path": row.get("path"),
            "status": row.get("Status"),
            "environment": row.get("@environment"),
            "cache_status": row.get("proxy.vercelCache"),
            "operation": self._extract_operation_from_message(row.get("Message", "")),
            "geo": {
                "country": row.get("Country Name"),
                "city": row.get("City Name"),
                "region": row.get("Subdivision Name"),
                "zip_code": row.get("zip_code") or self._extract_zip_from_message(row.get("Message", "")),
                "latitude": row.get("@network.client.geoip.location.latitude"),
                "longitude": row.get("@network.client.geoip.location.longitude"),
            },
            "raw_message": row.get("Message", ""),
        }
        print("    [_extract_csv_columns] End")
        return result

    def _normalize_duration(self, val: Optional[str]) -> Optional[float]:
        if not val:
            return None
        if isinstance(val, str):
            match = re.match(r"([\d.]+)(ms|s)?", val)
            if match:
                num, unit = match.groups()
                num = float(num)
                if unit == "s":
                    return num * 1000
                return num
        try:
            return float(val)
        except Exception:
            return None

    def _extract_operation_from_message(self, message: str) -> str:
        # Try to extract operation name from Message
        if not message:
            return "unknown"
        match = re.search(r"fetchAPI (https?://[\w.-]+/)([\w/]+)", message)
        if match:
            return match.group(2)
        return "unknown"

    def _extract_zip_from_message(self, message: str) -> Optional[str]:
        # Try to extract zip_code from cookies or embedded JSON
        if not message:
            return None
        # Valid Python regex for zip_code extraction
        match = re.search(r'zip_code["\']?\s*[:=]\s*["\']?(\d{5})', message)
        if match:
            return match.group(1)
        return None

    def _extract_message(self, message: str) -> Dict[str, Any]:
        print("    [_extract_message] Start")
        result = {}
        if not message:
            print("    [_extract_message] No message")
            return result
        # Only basic string checks, no regex
        result["has_cookies"] = "cookies:" in message
        result["has_headers"] = "headers:" in message
        result["has_embedded_json"] = '{' in message and '}' in message
        print("    [_extract_message] End")
        return result

    def _enrich_with_llm(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        prompt = self._build_llm_prompt(extracted_data)
        try:
            result = subprocess.run([
                "ollama", "run", self.llm_model
            ], input=prompt, capture_output=True, text=True, timeout=self.llm_timeout, check=True)
            raw_output = result.stdout.strip()
        except Exception as e:
            return {"error": f"Ollama call failed: {str(e)}"}
        json_text = self._extract_json_from_output(raw_output)
        if not json_text:
            return {"error": "No JSON found in LLM output", "raw_output": raw_output}
        try:
            insights = json.loads(json_text)
        except Exception as e:
            return {"error": f"JSON parse error: {str(e)}", "json_text": json_text, "raw_output": raw_output}
        return insights

    def _build_llm_prompt(self, extracted_data: Dict[str, Any]) -> str:
        preview = json.dumps(extracted_data, ensure_ascii=False, indent=2)
        prompt = f"""
You are an AI log analysis assistant. Given the following extracted log data, provide a JSON summary with:
- overall_health_grade (green/yellow/orange/red/purple)
- engineering_action_score (0.0-1.0)
- top_root_causes (list of strings)
- key_anomalies (list of strings)
- api_health (dict of operation name to emoji health bar)
- insight_highlights (list of strings)

Input log data:
```json
{preview}
```

Output only a single JSON object with the required fields.
"""
        return prompt

    def _extract_json_from_output(self, text: str) -> str:
        if not text:
            return ""
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        json_blocks = re.findall(r"\{.*?\}", text, re.DOTALL)
        if json_blocks:
            return max(json_blocks, key=len).strip()
        return ""

# Example usage:
# extractor = AIEnhancedExtractor()
# with open('datadog-log-parser/fetchapi_logs_sample.csv') as f:
#     reader = csv.DictReader(f)
#     for row in reader:
#         result = extractor.extract_from_row(row, enrich_with_llm=True)
#         print(json.dumps(result, indent=2))
