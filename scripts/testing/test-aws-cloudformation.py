#!/usr/bin/env python3
"""
Test script to debug Google Trends API for 'AWS CloudFormation'
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pytrends.request import TrendReq
    import pandas as pd
    print("✅ Successfully imported pytrends and pandas")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

def test_aws_cloudformation():
    """Test Google Trends API for 'AWS CloudFormation'"""
    print("\n🔍 Testing Google Trends API for 'AWS CloudFormation'")
    
    try:
        # Initialize pytrends
        print("📡 Initializing pytrends...")
        pytrends = TrendReq(hl='en-US', tz=120)
        
        # Build payload
        print("🔧 Building payload...")
        pytrends.build_payload(['AWS CloudFormation'], timeframe='today 12-m')
        
        # Test related_queries
        print("📊 Testing related_queries...")
        related_queries = pytrends.related_queries()
        print(f"   Type: {type(related_queries)}")
        print(f"   Content: {related_queries}")
        
        if related_queries:
            print(f"   Keys: {list(related_queries.keys())}")
            
            if 'AWS CloudFormation' in related_queries:
                print("   ✅ Found 'AWS CloudFormation' in related_queries")
                
                # Check top queries
                top_queries = related_queries['AWS CloudFormation'].get('top')
                print(f"   Top queries type: {type(top_queries)}")
                print(f"   Top queries: {top_queries}")
                
                if top_queries is not None and not top_queries.empty:
                    print(f"   ✅ Found {len(top_queries)} top queries")
                    print("   First few rows:")
                    print(top_queries.head())
                    
                    # Test our option generation logic
                    options = []
                    for idx, row in top_queries.head(20).iterrows():
                        if 'query' in row and 'value' in row and pd.notna(row['query']):
                            query = row['query']
                            score = row['value']
                            if query and score is not None:
                                option_with_score = f"{query}({score})"
                                options.append(option_with_score)
                    
                    print(f"   Generated options: {options}")
                    
                    # Test score extraction
                    def extract_score(option):
                        try:
                            if '(' in option and option.endswith(')'):
                                score_str = option.split('(')[-1].rstrip(')')
                                return int(score_str)
                            return 0
                        except:
                            return 0
                    
                    sorted_options = sorted(options, key=extract_score, reverse=True)
                    print(f"   Sorted by score: {sorted_options}")
                    
                    if sorted_options:
                        selected = sorted_options[0]
                        score = extract_score(selected)
                        print(f"   🎯 Selected: '{selected}' (score: {score})")
                else:
                    print("   ❌ No top queries found")
            else:
                print("   ❌ 'AWS CloudFormation' not found in related_queries")
        else:
            print("   ❌ related_queries is empty/None")
        
        # Test related_topics as backup
        print("\n📈 Testing related_topics as backup...")
        try:
            related_topics = pytrends.related_topics()
            print(f"   Type: {type(related_topics)}")
            print(f"   Content: {related_topics}")
        except Exception as e:
            print(f"   ❌ related_topics failed: {e}")
        
        # Test interest_over_time
        print("\n⏰ Testing interest_over_time...")
        try:
            interest = pytrends.interest_over_time()
            print(f"   Type: {type(interest)}")
            if interest is not None and not interest.empty:
                print(f"   Shape: {interest.shape}")
                print("   First few rows:")
                print(interest.head())
            else:
                print("   ❌ No interest data")
        except Exception as e:
            print(f"   ❌ interest_over_time failed: {e}")
            
    except Exception as e:
        print(f"❌ Error testing AWS CloudFormation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_aws_cloudformation()
