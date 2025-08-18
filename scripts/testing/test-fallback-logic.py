#!/usr/bin/env python3
"""
Test script to test fallback logic when no Google Trends data is available
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_fallback_logic():
    """Test the fallback logic for tools with no Google Trends data"""
    print("\n🔍 Testing fallback logic for tools with no Google Trends data")
    
    # Simulate our updated logic
    def get_google_trends_options(tool_name: str):
        """Simulate the updated function"""
        print(f"🌐 Calling Google Trends API for tool: '{tool_name}'")
        
        # Simulate no data found
        print("📡 Getting related queries...")
        print("⚠️  No related queries found")
        print("⚠️  No Google Trends data for '{tool_name}', using tool name as fallback")
        
        return [tool_name]  # Fallback to tool name
    
    def find_best_string_key(tool_name: str, options: List[str]):
        """Test our string key selection logic"""
        print(f"🔍 Selecting best string key for '{tool_name}' from {len(options)} options")
        
        if not options:
            print("⚠️  No options available")
            return None
        
        # Sort options by score (highest first)
        def extract_score(option):
            try:
                if '(' in option and option.endswith(')'):
                    score_str = option.split('(')[-1].rstrip(')')
                    return int(score_str)
                return 0
            except:
                return 0
        
        # Sort by score (highest first)
        sorted_options = sorted(options, key=extract_score, reverse=True)
        
        # Log all options with their scores
        for i, option in enumerate(sorted_options):
            score = extract_score(option)
            print(f"   📋 Option {i+1}: '{option}' (score: {score})")
        
        # Pick the highest scoring option
        selected = sorted_options[0] if sorted_options else None
        if selected:
            score = extract_score(selected)
            print(f"   ✅ Selected: '{selected}' (score: {score})")
        
        return selected
    
    # Test with a tool that has no Google Trends data
    tool_name = "AWS CloudFormation"
    print(f"\n🧪 Testing tool: {tool_name}")
    
    # Get options (should fallback to tool name)
    options = get_google_trends_options(tool_name)
    print(f"📋 Options returned: {options}")
    
    # Find best string key
    string_key = find_best_string_key(tool_name, options)
    print(f"🎯 Final string key: {string_key}")
    
    # Test with a tool that has Google Trends data
    print(f"\n🧪 Testing tool: dbt (with Google Trends data)")
    options_with_scores = ["dbt agriculture(100)", "dbt status(97)", "dbt data(40)"]
    string_key_with_scores = find_best_string_key("dbt", options_with_scores)
    print(f"🎯 Final string key: {string_key_with_scores}")

if __name__ == "__main__":
    test_fallback_logic()
