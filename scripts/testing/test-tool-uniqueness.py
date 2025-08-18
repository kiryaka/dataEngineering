#!/usr/bin/env python3
"""
Test script to check if tool names are uniquely searchable in Google Trends
"""

from pytrends.request import TrendReq
import pandas as pd
import time

def test_tool_uniqueness():
    """Test various tool names for uniqueness in Google Trends"""
    
    # Test different types of tools from our architecture
    test_tools = [
        # Storage tools
        "PostgreSQL",
        "ClickHouse", 
        "Apache Kafka",
        "Apache Spark",
        "Hadoop",
        
        # Modern tools
        "Databricks",
        "Snowflake",
        "dbt",
        "Airflow",
        "Superset",
        
        # Potentially ambiguous names
        "Spark",  # Could be Apache Spark, Databricks Spark, etc.
        "Kafka",  # Could be Apache Kafka, Confluent Kafka, etc.
        "Hive",   # Could be Apache Hive, Facebook Hive, etc.
        
        # Very specific names
        "Apache Airflow",
        "Apache Superset",
        "Apache NiFi",
        
        # Legacy tools
        "Cloudera",
        "Hortonworks",
        "MapReduce"
    ]
    
    print("🔍 Testing tool name uniqueness in Google Trends...")
    print("=" * 60)
    
    pytrends = TrendReq(hl='en-US', tz=120)
    
    for i, tool_name in enumerate(test_tools, 1):
        print(f"\n[{i}/{len(test_tools)}] Testing: {tool_name}")
        print("-" * 40)
        
        try:
            # Build payload
            pytrends.build_payload([tool_name], timeframe='today 12-m')
            
            # Get interest over time
            interest_data = pytrends.interest_over_time()
            if not interest_data.empty:
                print(f"✅ Found trends data: {len(interest_data)} data points")
                avg_interest = interest_data[tool_name].mean()
                print(f"📊 Average interest: {avg_interest:.1f}/100")
                
                # Check if the tool name appears exactly as expected
                if tool_name in interest_data.columns:
                    print(f"🎯 Exact match found: '{tool_name}'")
                else:
                    # Check what columns we actually got
                    actual_columns = [col for col in interest_data.columns if col != 'isPartial']
                    print(f"⚠️  Name mismatch. Got: {actual_columns}")
                
                # Get related queries to see if there's ambiguity
                try:
                    related_queries = pytrends.related_queries()
                    if related_queries and tool_name in related_queries:
                        top_queries = related_queries[tool_name].get('top')
                        if top_queries is not None and not top_queries.empty:
                            print(f"🔍 Top related queries:")
                            for idx, row in top_queries.head(3).iterrows():
                                print(f"  • {row['query']} (value: {row['value']})")
                            
                            # Check if the first result is the same as our search
                            if not top_queries.empty:
                                first_result = top_queries.iloc[0]['query']
                                if first_result.lower() == tool_name.lower():
                                    print(f"✅ First result matches exactly: '{first_result}'")
                                else:
                                    print(f"⚠️  First result differs: '{first_result}' vs '{tool_name}'")
                        else:
                            print("❌ No top queries found")
                    else:
                        print("❌ No related queries found")
                        
                except Exception as e:
                    print(f"⚠️  Error getting related queries: {e}")
                
                # Get suggestions to see alternatives
                try:
                    suggestions = pytrends.suggestions(tool_name)
                    if suggestions:
                        print(f"💡 Google suggestions:")
                        for suggestion in suggestions[:3]:
                            print(f"  • {suggestion.get('title', 'Unknown')} (type: {suggestion.get('type', 'Unknown')})")
                    else:
                        print("❌ No suggestions found")
                        
                except Exception as e:
                    print(f"⚠️  Error getting suggestions: {e}")
                
            else:
                print(f"❌ No trends data found")
            
            # Rate limiting
            if i < len(test_tools):
                time.sleep(2)
                
        except Exception as e:
            print(f"❌ Error testing '{tool_name}': {e}")
        
        print()
    
    print("=" * 60)
    print("🔍 Tool uniqueness testing complete!")

if __name__ == "__main__":
    test_tool_uniqueness()
