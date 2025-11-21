#!/usr/bin/env python3
"""
PREFIX PATTERN DISCOVERY SCRIPT
Analyzes the full CSV to discover ALL message prefix variations
"""
import csv
import re
from collections import Counter, defaultdict
from typing import Dict, List, Set, Tuple

class PrefixPatternDiscovery:
    def __init__(self, csv_file: str):
        self.csv_file = csv_file
        self.prefix_patterns = Counter()
        self.message_samples = defaultdict(list)
        self.analysis_results = {
            "total_messages": 0,
            "prefix_variations": {},
            "pattern_analysis": {},
            "recommendations": []
        }
    
    def discover_all_prefix_patterns(self) -> Dict:
        """Discover all possible message prefix patterns in the full CSV"""
        print("🔍 DISCOVERING ALL MESSAGE PREFIX PATTERNS...")
        print("=" * 80)
        
        with open(self.csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for i, row in enumerate(reader, 1):
                message = row.get('Message', '').strip()
                
                if message:
                    self.analysis_results["total_messages"] += 1
                    
                    # Extract potential prefix patterns
                    prefix_pattern = self._extract_prefix_pattern(message)
                    
                    if prefix_pattern:
                        self.prefix_patterns[prefix_pattern] += 1
                        
                        # Store sample messages for each pattern
                        if len(self.message_samples[prefix_pattern]) < 3:
                            self.message_samples[prefix_pattern].append({
                                "row": i,
                                "message_preview": message[:200] + "..." if len(message) > 200 else message
                            })
                
                if i % 100 == 0:
                    print(f"  📋 Processed {i} messages...")
        
        print(f"✅ Analysis complete! Found {len(self.prefix_patterns)} distinct prefix patterns")
        return self._analyze_patterns()
    
    def _extract_prefix_pattern(self, message: str) -> str:
        """Extract the prefix pattern from a message"""
        # Look for patterns at the start of the message
        
        # Pattern 1: fetchAPI variations (fetchAPI, fetchAPI 400, fetchAPI failed, etc.)
        fetch_match = re.match(r'^(fetchAPI[^h]*?)(?=https?://)', message)
        if fetch_match:
            return fetch_match.group(1).strip()
        
        # Pattern 2: Other API-like patterns
        api_match = re.match(r'^([a-zA-Z]+(?:\s+\d+)?(?:\s+[a-zA-Z]+)?)\s+https?://', message)
        if api_match:
            return api_match.group(1).strip()
        
        # Pattern 3: HTTP method patterns (GET, POST, etc.)
        http_match = re.match(r'^(GET|POST|PUT|DELETE|PATCH)\s+https?://', message)
        if http_match:
            return http_match.group(1).strip()
        
        # Pattern 4: Error patterns
        error_match = re.match(r'^(ERROR|WARN|INFO|DEBUG)\s*:?\s*', message)
        if error_match:
            return error_match.group(1).strip()
        
        # Pattern 5: Other patterns before HTTP URLs
        general_match = re.match(r'^([^h]+?)(?=https?://)', message)
        if general_match:
            prefix = general_match.group(1).strip()
            # Filter out very long or suspicious prefixes
            if len(prefix) < 50 and not prefix.endswith(('=', '"', "'")):
                return prefix
        
        # Pattern 6: Messages without HTTP URLs - check first few words
        words_match = re.match(r'^([a-zA-Z]+(?:\s+[a-zA-Z0-9]+){0,3})', message)
        if words_match and not message.startswith('http'):
            return words_match.group(1).strip()
        
        return "NO_PATTERN_DETECTED"
    
    def _analyze_patterns(self) -> Dict:
        """Analyze discovered patterns and provide insights"""
        print("\\n📊 ANALYZING DISCOVERED PATTERNS...")
        
        total_messages = self.analysis_results["total_messages"]
        
        # Categorize patterns
        fetchapi_patterns = {}
        error_patterns = {}
        http_patterns = {}
        other_patterns = {}
        
        for pattern, count in self.prefix_patterns.most_common():
            percentage = (count / total_messages) * 100
            
            pattern_info = {
                "count": count,
                "percentage": percentage,
                "samples": self.message_samples[pattern]
            }
            
            if "fetchAPI" in pattern:
                fetchapi_patterns[pattern] = pattern_info
            elif pattern.upper() in ["ERROR", "WARN", "INFO", "DEBUG"]:
                error_patterns[pattern] = pattern_info
            elif pattern.upper() in ["GET", "POST", "PUT", "DELETE", "PATCH"]:
                http_patterns[pattern] = pattern_info
            else:
                other_patterns[pattern] = pattern_info
        
        self.analysis_results.update({
            "prefix_variations": {
                "fetchapi_patterns": fetchapi_patterns,
                "error_patterns": error_patterns, 
                "http_patterns": http_patterns,
                "other_patterns": other_patterns
            },
            "pattern_analysis": {
                "total_unique_patterns": len(self.prefix_patterns),
                "most_common_pattern": self.prefix_patterns.most_common(1)[0] if self.prefix_patterns else None,
                "fetchapi_variants": len(fetchapi_patterns),
                "coverage_analysis": self._calculate_coverage()
            }
        })
        
        self._generate_recommendations()
        return self.analysis_results
    
    def _calculate_coverage(self) -> Dict:
        """Calculate how much of the data each pattern type covers"""
        total = self.analysis_results["total_messages"]
        
        fetchapi_total = sum(count for pattern, count in self.prefix_patterns.items() 
                           if "fetchAPI" in pattern)
        
        return {
            "fetchapi_coverage_percentage": (fetchapi_total / total) * 100 if total > 0 else 0,
            "fetchapi_message_count": fetchapi_total,
            "non_fetchapi_count": total - fetchapi_total
        }
    
    def _generate_recommendations(self):
        """Generate recommendations based on discovered patterns"""
        recommendations = []
        
        fetchapi_variants = len([p for p in self.prefix_patterns.keys() if "fetchAPI" in p])
        
        if fetchapi_variants > 1:
            recommendations.append({
                "priority": "HIGH",
                "category": "Pattern Diversity",
                "finding": f"Found {fetchapi_variants} fetchAPI variants",
                "action": "Update parser to handle all fetchAPI variations"
            })
        
        coverage = self._calculate_coverage()
        if coverage["fetchapi_coverage_percentage"] < 80:
            recommendations.append({
                "priority": "MEDIUM", 
                "category": "Coverage",
                "finding": f"fetchAPI patterns only cover {coverage['fetchapi_coverage_percentage']:.1f}% of messages",
                "action": "Implement parsers for other message types"
            })
        
        self.analysis_results["recommendations"] = recommendations
    
    def print_discovery_report(self):
        """Print comprehensive discovery report"""
        print("\\n" + "=" * 80)
        print("📋 PREFIX PATTERN DISCOVERY REPORT")
        print("=" * 80)
        
        print(f"📊 OVERVIEW:")
        print(f"  • Total Messages Analyzed: {self.analysis_results['total_messages']:,}")
        print(f"  • Unique Prefix Patterns: {self.analysis_results['pattern_analysis']['total_unique_patterns']}")
        
        # Show fetchAPI patterns
        fetchapi_patterns = self.analysis_results["prefix_variations"]["fetchapi_patterns"]
        if fetchapi_patterns:
            print(f"\\n🎯 FETCHAPI PATTERNS ({len(fetchapi_patterns)} variants):")
            for pattern, info in fetchapi_patterns.items():
                print(f"  • '{pattern}': {info['count']:,} occurrences ({info['percentage']:.1f}%)")
        
        # Show other significant patterns
        other_patterns = self.analysis_results["prefix_variations"]["other_patterns"]
        if other_patterns:
            print(f"\\n📦 OTHER SIGNIFICANT PATTERNS:")
            # Show top 10 other patterns
            sorted_others = sorted(other_patterns.items(), key=lambda x: x[1]['count'], reverse=True)
            for pattern, info in sorted_others[:10]:
                print(f"  • '{pattern}': {info['count']:,} occurrences ({info['percentage']:.1f}%)")
        
        # Show coverage analysis
        coverage = self.analysis_results["pattern_analysis"]["coverage_analysis"]
        print(f"\\n📈 COVERAGE ANALYSIS:")
        print(f"  • fetchAPI Coverage: {coverage['fetchapi_coverage_percentage']:.1f}% ({coverage['fetchapi_message_count']:,} messages)")
        print(f"  • Other Patterns: {100-coverage['fetchapi_coverage_percentage']:.1f}% ({coverage['non_fetchapi_count']:,} messages)")
        
        # Show recommendations
        recommendations = self.analysis_results["recommendations"]
        if recommendations:
            print(f"\\n💡 RECOMMENDATIONS:")
            for i, rec in enumerate(recommendations, 1):
                print(f"  {i}. [{rec['priority']}] {rec['category']}: {rec['action']}")
    
    def save_discovery_results(self, output_file: str = "prefix_pattern_discovery.json"):
        """Save discovery results to file"""
        import json
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.analysis_results, f, indent=2, ensure_ascii=False)
        
        print(f"\\n💾 Discovery results saved to: {output_file}")

def main():
    """Run prefix pattern discovery on full CSV"""
    print("🚀 STARTING COMPREHENSIVE PREFIX PATTERN DISCOVERY")
    print("🎯 Analyzing FULL CSV to find ALL message prefix variations...")
    
    # Use the FULL CSV file (all ~36k messages)
    discoverer = PrefixPatternDiscovery('fetchapi_logs.csv')
    
    # Discover all patterns
    results = discoverer.discover_all_prefix_patterns()
    
    # Print comprehensive report
    discoverer.print_discovery_report()
    
    # Save results
    discoverer.save_discovery_results()
    
    return results

if __name__ == "__main__":
    main()