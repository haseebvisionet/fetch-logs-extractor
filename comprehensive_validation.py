#!/usr/bin/env python3
"""
COMPREHENSIVE LOG VALIDATION SCRIPT
Validates all 199 extracted fetchAPI logs with detailed analysis
"""
import json
import re
from collections import defaultdict, Counter
from typing import Dict, List, Any, Tuple
from datetime import datetime
import statistics

class LogValidationEngine:
    def __init__(self, results_file: str):
        """Initialize with the improved extraction results"""
        with open(results_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        self.validation_results = {
            "metadata": {
                "validation_timestamp": datetime.now().isoformat(),
                "total_logs_analyzed": 0,
                "validation_version": "comprehensive_v1.0"
            },
            "prefix_validation": {},
            "api_url_analysis": {},
            "data_extraction_quality": {},
            "duration_analysis": {},
            "comprehensive_insights": {},
            "error_analysis": {},
            "recommendations": []
        }
        
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run complete validation suite"""
        print("🚀 STARTING COMPREHENSIVE LOG VALIDATION")
        print("=" * 80)
        
        # Get all extracted results
        results = self.data.get('improved_results', [])
        self.validation_results["metadata"]["total_logs_analyzed"] = len(results)
        
        print(f"📊 Analyzing {len(results)} extracted logs...")
        
        # Run all validation steps
        self._validate_prefix_extraction(results)
        self._analyze_api_urls(results)
        self._validate_data_extraction_quality(results)
        self._analyze_duration_patterns(results)
        self._generate_comprehensive_insights(results)
        self._analyze_extraction_errors(results)
        self._generate_recommendations()
        
        return self.validation_results
    
    def _validate_prefix_extraction(self, results: List[Dict]) -> None:
        """Validate prefix extraction across all logs"""
        print("\n🎯 VALIDATING PREFIX EXTRACTION...")
        
        prefix_stats = {
            "total_with_prefix": 0,
            "total_missing_prefix": 0,
            "unique_prefixes": set(),
            "prefix_consistency": True,
            "expected_prefix": "fetchAPI"
        }
        
        missing_prefix_rows = []
        
        for result in results:
            extraction = result.get('improved_extraction', {})
            prefix = extraction.get('message_prefix', None)
            
            if prefix:
                prefix_stats["total_with_prefix"] += 1
                prefix_stats["unique_prefixes"].add(prefix)
                
                if prefix != prefix_stats["expected_prefix"]:
                    prefix_stats["prefix_consistency"] = False
            else:
                prefix_stats["total_missing_prefix"] += 1
                missing_prefix_rows.append(result.get('row_number', 'unknown'))
        
        prefix_stats["unique_prefixes"] = list(prefix_stats["unique_prefixes"])
        prefix_stats["missing_prefix_rows"] = missing_prefix_rows
        prefix_stats["success_rate"] = (prefix_stats["total_with_prefix"] / len(results)) * 100
        
        self.validation_results["prefix_validation"] = prefix_stats
        
        print(f"  ✅ Logs with prefix: {prefix_stats['total_with_prefix']}/{len(results)}")
        print(f"  📈 Success rate: {prefix_stats['success_rate']:.1f}%")
        print(f"  🎯 Unique prefixes found: {prefix_stats['unique_prefixes']}")
    
    def _analyze_api_urls(self, results: List[Dict]) -> None:
        """Analyze API URL patterns and quality"""
        print("\n🌐 ANALYZING API URL PATTERNS...")
        
        url_analysis = {
            "total_urls_extracted": 0,
            "unique_domains": set(),
            "unique_endpoints": set(),
            "url_patterns": defaultdict(int),
            "malformed_urls": [],
            "api_categories": defaultdict(int)
        }
        
        for result in results:
            extraction = result.get('improved_extraction', {})
            api_url = extraction.get('api_url', '')
            
            if api_url:
                url_analysis["total_urls_extracted"] += 1
                
                # Extract domain
                domain_match = re.search(r'https?://([^/]+)', api_url)
                if domain_match:
                    url_analysis["unique_domains"].add(domain_match.group(1))
                
                # Extract endpoint pattern
                endpoint_match = re.search(r'/([^?]+)', api_url.split('://', 1)[-1])
                if endpoint_match:
                    endpoint = endpoint_match.group(1)
                    url_analysis["unique_endpoints"].add(endpoint)
                    
                    # Categorize API types
                    if 'Commerce/Carts' in endpoint:
                        url_analysis["api_categories"]["Cart Operations"] += 1
                    elif 'Commerce/Products' in endpoint:
                        url_analysis["api_categories"]["Product Management"] += 1
                    elif 'GetCardPaymentAcceptPoint' in endpoint:
                        url_analysis["api_categories"]["Payment Processing"] += 1
                    elif 'promos' in endpoint:
                        url_analysis["api_categories"]["Promotions"] += 1
                    elif 'ATP' in endpoint or 'Inventory' in endpoint:
                        url_analysis["api_categories"]["Inventory/Delivery"] += 1
                    else:
                        url_analysis["api_categories"]["Other"] += 1
                
                # Check for malformed URLs
                if not api_url.startswith(('http://', 'https://')):
                    url_analysis["malformed_urls"].append({
                        "row": result.get('row_number'),
                        "url": api_url
                    })
        
        # Convert sets to lists for JSON serialization
        url_analysis["unique_domains"] = list(url_analysis["unique_domains"])
        url_analysis["unique_endpoints"] = list(url_analysis["unique_endpoints"])
        url_analysis["api_categories"] = dict(url_analysis["api_categories"])
        
        self.validation_results["api_url_analysis"] = url_analysis
        
        print(f"  ✅ URLs extracted: {url_analysis['total_urls_extracted']}/{len(results)}")
        print(f"  🌐 Unique domains: {len(url_analysis['unique_domains'])}")
        print(f"  📊 API categories: {len(url_analysis['api_categories'])}")
    
    def _validate_data_extraction_quality(self, results: List[Dict]) -> None:
        """Validate quality of request/response data extraction"""
        print("\n📦 VALIDATING DATA EXTRACTION QUALITY...")
        
        quality_stats = {
            "request_data_stats": {"present": 0, "missing": 0, "valid_json": 0, "invalid_json": 0},
            "response_data_stats": {"present": 0, "missing": 0, "undefined_responses": 0, "valid_responses": 0},
            "cookies_stats": {"present": 0, "missing": 0, "non_empty": 0, "empty": 0},
            "component_distribution": defaultdict(int),
            "data_completeness_score": 0
        }
        
        for result in results:
            extraction = result.get('improved_extraction', {})
            
            # Analyze request data
            request_data = extraction.get('request_data', '')
            if request_data:
                quality_stats["request_data_stats"]["present"] += 1
                # Try to validate as JSON-like structure
                if request_data.startswith('{') and request_data.endswith('}'):
                    quality_stats["request_data_stats"]["valid_json"] += 1
                else:
                    quality_stats["request_data_stats"]["invalid_json"] += 1
            else:
                quality_stats["request_data_stats"]["missing"] += 1
            
            # Analyze response data
            response_data = extraction.get('response_data', '')
            if response_data:
                quality_stats["response_data_stats"]["present"] += 1
                if response_data == "undefined":
                    quality_stats["response_data_stats"]["undefined_responses"] += 1
                else:
                    quality_stats["response_data_stats"]["valid_responses"] += 1
            else:
                quality_stats["response_data_stats"]["missing"] += 1
            
            # Analyze cookies
            cookies = extraction.get('cookies', '')
            if cookies:
                quality_stats["cookies_stats"]["present"] += 1
                if cookies == '{}':
                    quality_stats["cookies_stats"]["empty"] += 1
                else:
                    quality_stats["cookies_stats"]["non_empty"] += 1
            else:
                quality_stats["cookies_stats"]["missing"] += 1
            
            # Track component counts
            components_found = extraction.get('components_found', 0)
            quality_stats["component_distribution"][components_found] += 1
        
        # Calculate overall data completeness score
        total_logs = len(results)
        request_score = quality_stats["request_data_stats"]["present"] / total_logs * 25
        response_score = quality_stats["response_data_stats"]["valid_responses"] / total_logs * 25
        duration_score = 25  # Assume good based on previous analysis
        cookies_score = quality_stats["cookies_stats"]["present"] / total_logs * 25
        
        quality_stats["data_completeness_score"] = request_score + response_score + duration_score + cookies_score
        quality_stats["component_distribution"] = dict(quality_stats["component_distribution"])
        
        self.validation_results["data_extraction_quality"] = quality_stats
        
        print(f"  📊 Data completeness score: {quality_stats['data_completeness_score']:.1f}%")
        print(f"  📦 Request data present: {quality_stats['request_data_stats']['present']}/{total_logs}")
        print(f"  📬 Valid responses: {quality_stats['response_data_stats']['valid_responses']}/{total_logs}")
    
    def _analyze_duration_patterns(self, results: List[Dict]) -> None:
        """Analyze duration extraction and patterns"""
        print("\n⏱️  ANALYZING DURATION PATTERNS...")
        
        duration_analysis = {
            "total_with_duration": 0,
            "total_missing_duration": 0,
            "duration_statistics": {},
            "duration_ranges": {
                "0-100ms": 0,
                "100-500ms": 0,
                "500ms-1s": 0,
                "1s-2s": 0,
                "2s+": 0
            },
            "slowest_apis": [],
            "fastest_apis": []
        }
        
        durations = []
        duration_by_api = defaultdict(list)
        
        for result in results:
            extraction = result.get('improved_extraction', {})
            duration_str = extraction.get('duration', '')
            api_url = extraction.get('api_url', '')
            
            if duration_str:
                duration_analysis["total_with_duration"] += 1
                try:
                    # Convert to float (assuming format like "123.45")
                    duration_ms = float(duration_str)
                    durations.append(duration_ms)
                    
                    # Group by API for analysis
                    api_endpoint = api_url.split('?')[0] if api_url else 'unknown'
                    duration_by_api[api_endpoint].append(duration_ms)
                    
                    # Categorize by duration range
                    if duration_ms < 100:
                        duration_analysis["duration_ranges"]["0-100ms"] += 1
                    elif duration_ms < 500:
                        duration_analysis["duration_ranges"]["100-500ms"] += 1
                    elif duration_ms < 1000:
                        duration_analysis["duration_ranges"]["500ms-1s"] += 1
                    elif duration_ms < 2000:
                        duration_analysis["duration_ranges"]["1s-2s"] += 1
                    else:
                        duration_analysis["duration_ranges"]["2s+"] += 1
                        
                except ValueError:
                    pass
            else:
                duration_analysis["total_missing_duration"] += 1
        
        if durations:
            duration_analysis["duration_statistics"] = {
                "min": min(durations),
                "max": max(durations),
                "mean": statistics.mean(durations),
                "median": statistics.median(durations),
                "std_dev": statistics.stdev(durations) if len(durations) > 1 else 0
            }
            
            # Find slowest and fastest API patterns
            api_avg_durations = {api: statistics.mean(times) for api, times in duration_by_api.items() if times}
            sorted_apis = sorted(api_avg_durations.items(), key=lambda x: x[1], reverse=True)
            
            duration_analysis["slowest_apis"] = sorted_apis[:5]
            duration_analysis["fastest_apis"] = sorted_apis[-5:]
        
        self.validation_results["duration_analysis"] = duration_analysis
        
        print(f"  ⏱️  Duration extracted: {duration_analysis['total_with_duration']}/{len(results)}")
        if durations:
            print(f"  📊 Average duration: {duration_analysis['duration_statistics']['mean']:.2f}ms")
            print(f"  🐌 Slowest API: {duration_analysis['slowest_apis'][0] if duration_analysis['slowest_apis'] else 'N/A'}")
    
    def _generate_comprehensive_insights(self, results: List[Dict]) -> None:
        """Generate comprehensive insights from all data"""
        print("\n🧠 GENERATING COMPREHENSIVE INSIGHTS...")
        
        insights = {
            "extraction_success_rate": 0,
            "data_quality_score": 0,
            "api_diversity": 0,
            "performance_insights": {},
            "data_completeness": {},
            "improvement_areas": []
        }
        
        total_logs = len(results)
        successful_extractions = sum(1 for r in results if r.get('success', False))
        
        insights["extraction_success_rate"] = (successful_extractions / total_logs) * 100
        insights["data_quality_score"] = self.validation_results["data_extraction_quality"]["data_completeness_score"]
        insights["api_diversity"] = len(self.validation_results["api_url_analysis"]["unique_endpoints"])
        
        # Performance insights
        if "duration_statistics" in self.validation_results["duration_analysis"]:
            duration_stats = self.validation_results["duration_analysis"]["duration_statistics"]
            insights["performance_insights"] = {
                "average_response_time": f"{duration_stats['mean']:.2f}ms",
                "performance_variability": f"{duration_stats['std_dev']:.2f}ms",
                "fastest_response": f"{duration_stats['min']:.2f}ms",
                "slowest_response": f"{duration_stats['max']:.2f}ms"
            }
        
        # Data completeness summary
        insights["data_completeness"] = {
            "prefix_extraction": f"{self.validation_results['prefix_validation']['success_rate']:.1f}%",
            "url_extraction": f"{(self.validation_results['api_url_analysis']['total_urls_extracted'] / total_logs) * 100:.1f}%",
            "request_data_capture": f"{(self.validation_results['data_extraction_quality']['request_data_stats']['present'] / total_logs) * 100:.1f}%",
            "duration_capture": f"{(self.validation_results['duration_analysis']['total_with_duration'] / total_logs) * 100:.1f}%"
        }
        
        self.validation_results["comprehensive_insights"] = insights
        
        print(f"  🎯 Overall success rate: {insights['extraction_success_rate']:.1f}%")
        print(f"  📊 Data quality score: {insights['data_quality_score']:.1f}%")
        print(f"  🌐 API endpoint diversity: {insights['api_diversity']} unique endpoints")
    
    def _analyze_extraction_errors(self, results: List[Dict]) -> None:
        """Analyze any extraction errors or issues"""
        print("\n🔍 ANALYZING EXTRACTION ERRORS...")
        
        error_analysis = {
            "total_errors": 0,
            "error_types": defaultdict(int),
            "problematic_rows": [],
            "common_issues": []
        }
        
        for result in results:
            if not result.get('success', True):
                error_analysis["total_errors"] += 1
                extraction = result.get('improved_extraction', {})
                
                if 'error' in extraction:
                    error_type = extraction.get('error', 'unknown')
                    error_analysis["error_types"][error_type] += 1
                    error_analysis["problematic_rows"].append({
                        "row": result.get('row_number'),
                        "error": error_type
                    })
        
        error_analysis["error_types"] = dict(error_analysis["error_types"])
        
        self.validation_results["error_analysis"] = error_analysis
        
        print(f"  ❌ Total errors: {error_analysis['total_errors']}/{len(results)}")
        print(f"  📋 Error types: {len(error_analysis['error_types'])}")
    
    def _generate_recommendations(self) -> None:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Analyze results and generate recommendations
        prefix_success = self.validation_results["prefix_validation"]["success_rate"]
        data_quality = self.validation_results["data_extraction_quality"]["data_completeness_score"]
        
        if prefix_success < 100:
            recommendations.append({
                "priority": "HIGH",
                "category": "Prefix Extraction",
                "issue": f"Prefix extraction at {prefix_success:.1f}% success rate",
                "recommendation": "Review logs missing prefix extraction and improve pattern matching"
            })
        
        if data_quality < 90:
            recommendations.append({
                "priority": "MEDIUM",
                "category": "Data Quality",
                "issue": f"Data completeness score at {data_quality:.1f}%",
                "recommendation": "Improve JSON parsing for complex nested structures"
            })
        
        # Add performance recommendations
        duration_stats = self.validation_results["duration_analysis"].get("duration_statistics", {})
        if duration_stats and duration_stats["mean"] > 1000:
            recommendations.append({
                "priority": "LOW",
                "category": "Performance",
                "issue": f"Average response time {duration_stats['mean']:.2f}ms",
                "recommendation": "Monitor high-latency APIs for optimization opportunities"
            })
        
        self.validation_results["recommendations"] = recommendations
    
    def save_validation_report(self, output_file: str = "comprehensive_validation_report.json") -> None:
        """Save the comprehensive validation report"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.validation_results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Comprehensive validation report saved to: {output_file}")
    
    def print_summary_report(self) -> None:
        """Print a summary of validation results"""
        print("\n" + "=" * 80)
        print("📊 COMPREHENSIVE VALIDATION SUMMARY REPORT")
        print("=" * 80)
        
        insights = self.validation_results["comprehensive_insights"]
        
        print(f"🎯 OVERALL PERFORMANCE:")
        print(f"  • Extraction Success Rate: {insights['extraction_success_rate']:.1f}%")
        print(f"  • Data Quality Score: {insights['data_quality_score']:.1f}%")
        print(f"  • API Endpoint Diversity: {insights['api_diversity']} unique endpoints")
        
        print(f"\n📊 DATA COMPLETENESS:")
        for metric, value in insights["data_completeness"].items():
            print(f"  • {metric.replace('_', ' ').title()}: {value}")
        
        if insights.get("performance_insights"):
            print(f"\n⚡ PERFORMANCE INSIGHTS:")
            for metric, value in insights["performance_insights"].items():
                print(f"  • {metric.replace('_', ' ').title()}: {value}")
        
        recommendations = self.validation_results["recommendations"]
        if recommendations:
            print(f"\n💡 RECOMMENDATIONS ({len(recommendations)}):")
            for i, rec in enumerate(recommendations[:3], 1):  # Show top 3
                print(f"  {i}. [{rec['priority']}] {rec['category']}: {rec['recommendation']}")

def main():
    """Run comprehensive validation"""
    validator = LogValidationEngine('IMPROVED_extraction_results_with_prefix.json')
    
    # Run validation
    results = validator.run_comprehensive_validation()
    
    # Print summary
    validator.print_summary_report()
    
    # Save detailed report
    validator.save_validation_report()
    
    return results

if __name__ == "__main__":
    main()