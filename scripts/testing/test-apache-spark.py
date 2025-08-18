#!/usr/bin/env python3
"""
Test script for Apache Spark topic ID extraction using pytrends
"""

from pytrends.request import TrendReq
import pandas as pd

def test_apache_spark():
    """Test Apache Spark topic ID extraction"""
    
    print("🔍 Testing Apache Spark topic ID extraction...")
    
    try:
        # Initialize pytrends
        pytrends = TrendReq(hl='en-US', tz=120)
        print("✅ pytrends initialized")
        
        # Build payload for Apache Spark
        pytrends.build_payload(["Apache Spark"], geo='US')
        print("✅ Payload built for Apache Spark")
        
        # Get interest over time first
        interest_data = pytrends.interest_over_time()
        if not interest_data.empty:
            print(f"✅ Interest data retrieved: {len(interest_data)} data points")
            avg_interest = interest_data['Apache Spark'].mean()
            print(f"📊 Average interest: {avg_interest:.1f}/100")
        
        # Try to get related topics
        print("\n🔍 Getting related topics...")
        try:
            related = pytrends.related_topics()
            print(f"📋 Related topics structure: {type(related)}")
            
            if related and 'Apache Spark' in related:
                print("✅ Found related topics for Apache Spark")
                apache_spark_topics = related['Apache Spark']
                print(f"📋 Topic keys: {list(apache_spark_topics.keys())}")
                
                # Check both 'top' and 'rising' topics
                for topic_type in ['top', 'rising']:
                    if topic_type in apache_spark_topics:
                        topics = apache_spark_topics[topic_type]
                        if topics is not None and not topics.empty:
                            print(f"\n📊 {topic_type.title()} topics:")
                            print(topics.head())
                            print(f"📋 Columns: {list(topics.columns)}")
                            
                            # Look for topic IDs (mid)
                            if 'mid' in topics.columns:
                                print(f"🎯 Found 'mid' column with topic IDs!")
                                for idx, row in topics.head().iterrows():
                                    if 'mid' in row and pd.notna(row['mid']):
                                        print(f"  ✅ Topic ID: {row['mid']} for '{row.get('topic_title', 'Unknown')}'")
                                        print(f"     Type: {row.get('topic_type', 'Unknown')}")
                            else:
                                print(f"❌ No 'mid' column found in {topic_type} topics")
                        else:
                            print(f"❌ No {topic_type} topics data")
                    else:
                        print(f"❌ No {topic_type} key in related topics")
            else:
                print("❌ No related topics found for Apache Spark")
                
        except Exception as e:
            print(f"⚠️  Error getting related topics: {e}")
            import traceback
            traceback.print_exc()
        
        # Also try related queries
        print("\n🔍 Getting related queries...")
        try:
            related_queries = pytrends.related_queries()
            if related_queries and 'Apache Spark' in related_queries:
                print("✅ Found related queries for Apache Spark")
                apache_spark_queries = related_queries['Apache Spark']
                print(f"📋 Query keys: {list(apache_spark_queries.keys())}")
                
                for query_type in ['top', 'rising']:
                    if query_type in apache_spark_queries:
                        queries = apache_spark_queries[query_type]
                        if queries is not None and not queries.empty:
                            print(f"\n📊 {query_type.title()} queries:")
                            print(queries.head())
            else:
                print("❌ No related queries found for Apache Spark")
                
        except Exception as e:
            print(f"⚠️  Error getting related queries: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Testing Apache Spark Topic ID Extraction")
    print("=" * 50)
    
    test_apache_spark()
    
    print("\n" + "=" * 50)
    print("🔍 Test complete!")
