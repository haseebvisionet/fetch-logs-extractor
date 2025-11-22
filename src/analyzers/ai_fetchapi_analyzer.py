#!/usr/bin/env python3
"""
AI-Based FetchAPI Analysis Report Generator
Analyzes the enhanced fetchAPI data and generates comprehensive insights
"""

import json
import statistics
import re
import os
from datetime import datetime
from collections import defaultdict

class AIFetchAPIAnalyzer:
    def __init__(self):
        self.analysis_results = {}
        self.insights = []
        self.recommendations = []
        self.anomalies = []
        
    def load_enhanced_data(self, file_path):
        """Load the enhanced fetchAPI data with actual values"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading data: {e}")
            return None

    def analyze_performance_patterns(self, data):
        """AI analysis of performance patterns"""
        print("🤖 Analyzing performance patterns...")
        
        operations = data.get('api_operations_with_values', {})
        performance_analysis = {}
        
        for op_name, op_data in operations.items():
            timing_data = op_data.get('timing_data', [])
            if not timing_data:
                continue
                
            # Statistical analysis
            stats = {
                'mean': statistics.mean(timing_data),
                'median': statistics.median(timing_data),
                'std_dev': statistics.stdev(timing_data) if len(timing_data) > 1 else 0,
                'min': min(timing_data),
                'max': max(timing_data),
                'call_count': len(timing_data),
                'variance': statistics.variance(timing_data) if len(timing_data) > 1 else 0
            }
            
            # Performance classification
            if stats['mean'] < 100:
                performance_tier = 'Excellent'
            elif stats['mean'] < 500:
                performance_tier = 'Good'
            elif stats['mean'] < 1000:
                performance_tier = 'Acceptable'
            elif stats['mean'] < 2000:
                performance_tier = 'Poor'
            else:
                performance_tier = 'Critical'
                
            # Consistency analysis
            cv = (stats['std_dev'] / stats['mean']) * 100 if stats['mean'] > 0 else 0
            if cv < 20:
                consistency = 'Very Consistent'
            elif cv < 50:
                consistency = 'Consistent'
            elif cv < 100:
                consistency = 'Moderately Variable'
            else:
                consistency = 'Highly Variable'
                
            performance_analysis[op_name] = {
                'statistics': stats,
                'performance_tier': performance_tier,
                'consistency': consistency,
                'coefficient_of_variation': cv
            }
            
            # Generate insights
            if performance_tier == 'Critical':
                self.anomalies.append(f"🚨 {op_name}: Critical performance ({stats['mean']:.1f}ms average)")
            elif cv > 100:
                self.anomalies.append(f"⚠️ {op_name}: Highly variable performance (CV: {cv:.1f}%)")
                
        return performance_analysis

    def analyze_financial_patterns(self, data):
        """AI analysis of financial data patterns"""
        print("🤖 Analyzing financial patterns...")
        
        financial_insights = {
            'cart_values': [],
            'payment_amounts': [],
            'tax_patterns': [],
            'discount_patterns': [],
            'financing_patterns': []
        }
        
        operations = data.get('api_operations_with_values', {})
        
        for op_name, op_data in operations.items():
            # Analyze response samples for financial data
            for sample in op_data.get('response_samples', []):
                values = sample.get('values', {})
                
                # Extract financial values
                if 'TotalSalesAmount' in values and isinstance(values['TotalSalesAmount'], (int, float)):
                    financial_insights['cart_values'].append(values['TotalSalesAmount'])
                    
                if 'AmountDue' in values and isinstance(values['AmountDue'], (int, float)):
                    financial_insights['payment_amounts'].append(values['AmountDue'])
                    
                if 'TaxAmount' in values and isinstance(values['TaxAmount'], (int, float)):
                    financial_insights['tax_patterns'].append(values['TaxAmount'])
                    
                if 'DiscountAmount' in values and isinstance(values['DiscountAmount'], (int, float)):
                    financial_insights['discount_patterns'].append(values['DiscountAmount'])
                    
                # Analyze Affirm financing patterns
                if op_name == 'AffirmPromoAPI' and 'promo' in values:
                    promo_text = str(values['promo'])
                    # Extract monthly payment amounts
                    payment_match = re.search(r'\$(\d+)/mo', promo_text)
                    if payment_match:
                        financial_insights['financing_patterns'].append(int(payment_match.group(1)))
        
        # Generate financial insights
        insights = {}
        
        if financial_insights['cart_values']:
            cart_stats = {
                'average_cart': statistics.mean(financial_insights['cart_values']),
                'median_cart': statistics.median(financial_insights['cart_values']),
                'max_cart': max(financial_insights['cart_values']),
                'min_cart': min(financial_insights['cart_values']),
                'total_volume': sum(financial_insights['cart_values'])
            }
            insights['cart_analysis'] = cart_stats
            
            # Business insights
            if cart_stats['average_cart'] > 1500:
                self.insights.append(f"💰 High-value transactions: Average cart ${cart_stats['average_cart']:.2f}")
            
        if financial_insights['financing_patterns']:
            financing_stats = {
                'average_monthly': statistics.mean(financial_insights['financing_patterns']),
                'financing_options': list(set(financial_insights['financing_patterns']))
            }
            insights['financing_analysis'] = financing_stats
            
        return insights

    def analyze_operational_patterns(self, data):
        """AI analysis of operational patterns"""
        print("🤖 Analyzing operational patterns...")
        
        operations = data.get('api_operations_with_values', {})
        operational_insights = {}
        
        # API usage patterns
        usage_patterns = {}
        channel_patterns = defaultdict(int)
        warehouse_patterns = defaultdict(int)
        status_patterns = defaultdict(int)
        
        for op_name, op_data in operations.items():
            usage_patterns[op_name] = op_data.get('call_count', 0)
            
            # Analyze operational data from samples
            for sample in op_data.get('response_samples', []):
                values = sample.get('values', {})
                
                if 'ChannelId' in values:
                    channel_patterns[values['ChannelId']] += 1
                    
                if 'WarehouseId' in values:
                    warehouse_patterns[values['WarehouseId']] += 1
                    
                if 'CartStatusValue' in values:
                    status_patterns[values['CartStatusValue']] += 1
        
        # Generate operational insights
        most_used_api = max(usage_patterns.items(), key=lambda x: x[1])
        self.insights.append(f"📊 Most used API: {most_used_api[0]} ({most_used_api[1]} calls)")
        
        if channel_patterns:
            primary_channel = max(channel_patterns.items(), key=lambda x: x[1])
            operational_insights['primary_channel'] = primary_channel[0]
            self.insights.append(f"🏪 Primary channel: {primary_channel[0]} ({primary_channel[1]} transactions)")
            
        if warehouse_patterns:
            primary_warehouse = max(warehouse_patterns.items(), key=lambda x: x[1])
            operational_insights['primary_warehouse'] = primary_warehouse[0]
            
        return operational_insights

    def analyze_error_patterns(self, data):
        """AI analysis of error and issue patterns"""
        print("🤖 Analyzing error patterns...")
        
        operations = data.get('api_operations_with_values', {})
        error_insights = {
            'response_issues': [],
            'performance_issues': [],
            'data_quality_issues': []
        }
        
        for op_name, op_data in operations.items():
            timing_data = op_data.get('timing_data', [])
            
            # Performance-based error detection
            if timing_data:
                avg_time = statistics.mean(timing_data)
                max_time = max(timing_data)
                
                if avg_time > 2000:
                    error_insights['performance_issues'].append({
                        'operation': op_name,
                        'issue': 'Slow average response time',
                        'value': f'{avg_time:.1f}ms',
                        'severity': 'High'
                    })
                    
                if max_time > 10000:
                    error_insights['performance_issues'].append({
                        'operation': op_name,
                        'issue': 'Extreme response time detected',
                        'value': f'{max_time:.1f}ms',
                        'severity': 'Critical'
                    })
            
            # Data quality analysis
            response_samples = op_data.get('response_samples', [])
            if response_samples:
                for sample in response_samples:
                    size = sample.get('size_bytes', 0)
                    if size < 50:
                        error_insights['data_quality_issues'].append({
                            'operation': op_name,
                            'issue': 'Suspiciously small response',
                            'value': f'{size} bytes',
                            'row': sample.get('row_number')
                        })
        
        return error_insights

    def generate_recommendations(self, performance_analysis, financial_insights, operational_insights, error_insights):
        """AI-generated recommendations"""
        print("🤖 Generating AI recommendations...")
        
        # Performance recommendations
        critical_apis = [op for op, data in performance_analysis.items() 
                        if data['performance_tier'] == 'Critical']
        if critical_apis:
            self.recommendations.append({
                'category': 'Performance Optimization',
                'priority': 'High',
                'recommendation': f"Optimize critical APIs: {', '.join(critical_apis)}",
                'impact': 'Significant improvement in user experience'
            })
            
        variable_apis = [op for op, data in performance_analysis.items() 
                        if data['coefficient_of_variation'] > 100]
        if variable_apis:
            self.recommendations.append({
                'category': 'Performance Consistency',
                'priority': 'Medium',
                'recommendation': f"Investigate performance variability in: {', '.join(variable_apis)}",
                'impact': 'More predictable response times'
            })
        
        # Financial recommendations
        if 'cart_analysis' in financial_insights:
            avg_cart = financial_insights['cart_analysis']['average_cart']
            if avg_cart > 1000:
                self.recommendations.append({
                    'category': 'Business Intelligence',
                    'priority': 'Medium',
                    'recommendation': f"High-value cart average (${avg_cart:.2f}) - consider premium support channels",
                    'impact': 'Enhanced customer experience for high-value customers'
                })
        
        # Operational recommendations
        if error_insights['performance_issues']:
            self.recommendations.append({
                'category': 'Infrastructure',
                'priority': 'High',
                'recommendation': "Review infrastructure capacity for slow-performing APIs",
                'impact': 'Reduced response times and improved reliability'
            })

    def generate_ai_report(self, data_file_path):
        """Generate comprehensive AI analysis report"""
        print("🤖 Starting AI-based analysis...")
        
        # Load data
        data = self.load_enhanced_data(data_file_path)
        if not data:
            return None
            
        # Perform AI analysis
        performance_analysis = self.analyze_performance_patterns(data)
        financial_insights = self.analyze_financial_patterns(data)
        operational_insights = self.analyze_operational_patterns(data)
        error_insights = self.analyze_error_patterns(data)
        
        # Generate recommendations
        self.generate_recommendations(performance_analysis, financial_insights, operational_insights, error_insights)
        
        # Compile comprehensive report
        report = {
            'metadata': {
                'report_generated': datetime.now().isoformat(),
                'analyzer_version': 'AI_v1.0',
                'data_source': data_file_path,
                'total_operations_analyzed': len(data.get('api_operations_with_values', {})),
                'analysis_completeness': 'Comprehensive'
            },
            'executive_summary': {
                'total_api_calls': data.get('extraction_statistics', {}).get('total_processed', 0),
                'unique_operations': len(data.get('api_operations_with_values', {})),
                'performance_health': self.calculate_performance_health(performance_analysis),
                'key_insights_count': len(self.insights),
                'critical_issues_count': len([a for a in self.anomalies if '🚨' in a]),
                'recommendations_count': len(self.recommendations)
            },
            'ai_insights': {
                'performance_analysis': performance_analysis,
                'financial_insights': financial_insights,
                'operational_insights': operational_insights,
                'error_analysis': error_insights,
                'key_insights': self.insights,
                'anomalies_detected': self.anomalies,
                'ai_recommendations': self.recommendations
            },
            'detailed_findings': self.generate_detailed_findings(performance_analysis, financial_insights),
            'action_items': self.generate_action_items(),
            'risk_assessment': self.generate_risk_assessment(error_insights, performance_analysis)
        }
        
        return report

    def calculate_performance_health(self, performance_analysis):
        """Calculate overall performance health score"""
        if not performance_analysis:
            return 0
            
        tier_scores = {'Excellent': 100, 'Good': 80, 'Acceptable': 60, 'Poor': 40, 'Critical': 20}
        scores = [tier_scores.get(data['performance_tier'], 0) for data in performance_analysis.values()]
        
        return sum(scores) / len(scores) if scores else 0

    def generate_detailed_findings(self, performance_analysis, financial_insights):
        """Generate detailed findings section"""
        findings = []
        
        # Performance findings
        if performance_analysis:
            fastest = min(performance_analysis.items(), key=lambda x: x[1]['statistics']['mean'])
            slowest = max(performance_analysis.items(), key=lambda x: x[1]['statistics']['mean'])
            
            findings.append({
                'category': 'Performance',
                'finding': f"Fastest API: {fastest[0]} ({fastest[1]['statistics']['mean']:.1f}ms average)",
                'impact': 'Benchmark for optimization'
            })
            
            findings.append({
                'category': 'Performance',
                'finding': f"Slowest API: {slowest[0]} ({slowest[1]['statistics']['mean']:.1f}ms average)",
                'impact': 'Primary optimization target'
            })
        
        # Financial findings
        if 'cart_analysis' in financial_insights:
            cart_stats = financial_insights['cart_analysis']
            findings.append({
                'category': 'Business',
                'finding': f"Total transaction volume: ${cart_stats['total_volume']:.2f}",
                'impact': 'Revenue visibility'
            })
            
        return findings

    def generate_action_items(self):
        """Generate prioritized action items"""
        return [
            {
                'priority': 'P1',
                'action': 'Address critical performance issues in identified APIs',
                'timeline': 'Immediate (1-2 weeks)',
                'owner': 'Platform Team'
            },
            {
                'priority': 'P2', 
                'action': 'Implement performance monitoring for variable APIs',
                'timeline': 'Short-term (2-4 weeks)',
                'owner': 'DevOps Team'
            },
            {
                'priority': 'P3',
                'action': 'Analyze customer journey patterns from financial data',
                'timeline': 'Medium-term (1-2 months)',
                'owner': 'Business Analysis Team'
            }
        ]

    def generate_risk_assessment(self, error_insights, performance_analysis):
        """Generate risk assessment"""
        risks = []
        
        critical_count = len([op for op, data in performance_analysis.items() 
                            if data['performance_tier'] == 'Critical'])
        
        if critical_count > 0:
            risks.append({
                'risk': 'Performance Degradation',
                'probability': 'High',
                'impact': 'High',
                'mitigation': 'Immediate performance optimization required'
            })
            
        perf_issues = len(error_insights.get('performance_issues', []))
        if perf_issues > 5:
            risks.append({
                'risk': 'Service Reliability',
                'probability': 'Medium',
                'impact': 'Medium',
                'mitigation': 'Infrastructure capacity review needed'
            })
            
        return risks

def main():
    analyzer = AIFetchAPIAnalyzer()
    
    # Generate AI report - detect if sample or full data
    import sys
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
        if '/samples/' in data_file:
            output_file = '../../outputs/samples/reports/AI_FETCHAPI_ANALYSIS_REPORT.json'
        else:
            output_file = '../../outputs/full/reports/AI_FETCHAPI_ANALYSIS_REPORT.json'
    else:
        # Default to sample data
        data_file = '../../outputs/samples/extractions/ENHANCED_FETCHAPI_WITH_VALUES.json'
        output_file = '../../outputs/samples/reports/AI_FETCHAPI_ANALYSIS_REPORT.json'
    
    report = analyzer.generate_ai_report(data_file)
    
    if report:
        # Save AI report
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
            
        print("✅ AI Analysis completed!")
        print(f"💾 Report saved to: {output_file}")
        
        # Print executive summary
        summary = report['executive_summary']
        print(f"\n🎯 EXECUTIVE SUMMARY:")
        print(f"   📊 Total API Calls: {summary['total_api_calls']}")
        print(f"   🔧 Operations Analyzed: {summary['unique_operations']}")
        print(f"   📈 Performance Health: {summary['performance_health']:.1f}/100")
        print(f"   💡 Key Insights: {summary['key_insights_count']}")
        print(f"   🚨 Critical Issues: {summary['critical_issues_count']}")
        print(f"   📋 Recommendations: {summary['recommendations_count']}")
        
        # Print top insights
        insights = report['ai_insights']['key_insights']
        if insights:
            print(f"\n🔍 TOP AI INSIGHTS:")
            for insight in insights[:3]:
                print(f"   {insight}")
                
        # Print top recommendations
        recommendations = report['ai_insights']['ai_recommendations']
        if recommendations:
            print(f"\n💡 AI RECOMMENDATIONS:")
            for rec in recommendations[:2]:
                print(f"   [{rec['priority']}] {rec['recommendation']}")

if __name__ == "__main__":
    main()