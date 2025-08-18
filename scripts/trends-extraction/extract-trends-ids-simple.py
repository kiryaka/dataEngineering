#!/usr/bin/env python3
"""
Simple Google Trends ID Extractor for Data Platform Tools

This script uses a simpler approach to find Google Trends IDs by:
1. Searching Google Trends for each tool
2. Extracting the trends ID from the search results
3. Updating the YAML files with the found IDs
"""

import os
import yaml
import time
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests

class SimpleTrendsIdExtractor:
    def __init__(self, base_dir: str = "../src/data/columns", sleep_seconds: int = 10):
        self.base_dir = Path(base_dir)
        self.sleep_seconds = sleep_seconds
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        
    def search_trends_simple(self, query: str) -> Optional[str]:
        """
        Search Google Trends for a query and extract the trends ID.
        Uses a simpler approach by searching and parsing the results.
        """
        try:
            print(f"    🔍 Searching for: {query}")
            
            # Search Google Trends
            search_url = "https://trends.google.com/trends/explore"
            params = {
                'q': query,
                'hl': 'en-US',
                'tz': '-120'
            }
            
            response = self.session.get(search_url, params=params)
            
            if response.status_code == 200:
                content = response.text
                
                # Look for trends ID patterns in the HTML
                # Google Trends IDs typically look like: m/0k4p, m/02pct, etc.
                trends_id_pattern = r'm/\w+'
                matches = re.findall(trends_id_pattern, content)
                
                if matches:
                    # Take the first match that looks like a trends ID
                    for match in matches:
                        if len(match) >= 3 and match.startswith('m/'):
                            print(f"      ✅ Found trends ID: {match}")
                            return match
                
                # Alternative: look for the trends data in the page
                if 'trends' in content.lower() and query.lower() in content.lower():
                    print(f"      ⚠️  Found trends data but no ID - may need manual extraction")
                    return None
                else:
                    print(f"      ❌ No trends data found")
                    return None
                    
            elif response.status_code == 429:
                print(f"      ⚠️  Rate limited - waiting 30 seconds...")
                time.sleep(30)  # Wait 30 seconds for rate limiting
                return None
            elif response.status_code == 503:
                print(f"      ⚠️  Service temporarily unavailable - waiting 60 seconds...")
                time.sleep(60)  # Wait 60 seconds for service issues
                return None
            else:
                print(f"      ❌ Request failed: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"      ❌ Error searching for '{query}': {e}")
            return None
    
    def extract_tool_names(self, data: Dict) -> List[Tuple[str, str]]:
        """
        Recursively extract all tool names and their paths from YAML data.
        Returns list of (tool_name, file_path) tuples.
        """
        tools = []
        
        def extract_recursive(obj, current_path=""):
            if isinstance(obj, dict):
                if 'tools' in obj and isinstance(obj['tools'], list):
                    # This is a detailed item with tools array
                    for tool in obj['tools']:
                        if isinstance(tool, dict) and 'name' in tool:
                            tool_path = f"{current_path}.{tool['name']}" if current_path else tool['name']
                            tools.append((tool['name'], tool_path))
                
                # Recursively process all object properties
                for key, value in obj.items():
                    new_path = f"{current_path}.{key}" if current_path else key
                    extract_recursive(value, new_path)
                    
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    new_path = f"{current_path}[{i}]" if current_path else f"[{i}]"
                    extract_recursive(item, new_path)
        
        extract_recursive(data)
        return tools
    
    def process_yaml_file(self, file_path: Path) -> Tuple[int, int]:
        """
        Process a single YAML file and update tools with trends IDs.
        Returns (updated_count, total_count).
        """
        try:
            print(f"Processing: {file_path}")
            
            # Read and parse YAML file
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if not data:
                print(f"  ⚠️  Empty or invalid YAML file")
                return 0, 0
            
            # Extract all tool names
            tools = self.extract_tool_names(data)
            print(f"  Found {len(tools)} tools")
            
            updated_count = 0
            
            for i, (tool_name, tool_path) in enumerate(tools, 1):
                print(f"  [{i}/{len(tools)}] Processing: {tool_name}")
                
                # Check if tool already has a trends_id
                if self.tool_has_trends_id(data, tool_path):
                    print(f"    ⏭️  Already has trends_id, skipping...")
                    continue
                
                # Search for trends ID
                trends_id = self.search_trends_simple(tool_name)
                
                if trends_id:
                    print(f"    ✅ Found ID: {trends_id}")
                    
                    # Update the tool in the data structure
                    self.update_tool_trends_id(data, tool_path, trends_id)
                    updated_count += 1
                    
                    # Save progress after each successful update
                    with open(file_path, 'w', encoding='utf-8') as f:
                        yaml.dump(data, f, default_flow_style=False, indent=2, width=120)
                    print(f"    💾 Progress saved")
                else:
                    print(f"    ❌ No trends ID found")
                
                # Rate limiting to be respectful to Google
                # Longer sleep between requests to avoid rate limiting
                if i < len(tools):  # Don't sleep after the last tool
                    sleep_time = self.sleep_seconds  # Use the configured sleep time
                    print(f"    😴 Sleeping {sleep_time} seconds before next request...")
                    time.sleep(sleep_time)
            
            print(f"  ✅ Updated {updated_count}/{len(tools)} tools")
            return updated_count, len(tools)
            
        except Exception as e:
            print(f"  ❌ Error processing {file_path}: {e}")
            return 0, 0
    
    def update_tool_trends_id(self, data: Dict, tool_path: str, trends_id: str):
        """
        Update a specific tool's trends_id in the data structure.
        """
        try:
            # Navigate to the tool using the path
            path_parts = tool_path.split('.')
            current = data
            
            # Navigate through the path
            for part in path_parts[:-1]:
                if part.startswith('[') and part.endswith(']'):
                    # Array index
                    index = int(part[1:-1])
                    current = current[index]
                else:
                    # Object key
                    current = current[part]
            
            # Find the tool with matching name
            if 'tools' in current and isinstance(current['tools'], list):
                for tool in current['tools']:
                    if isinstance(tool, dict) and tool.get('name') == path_parts[-1]:
                        tool['trends_id'] = trends_id
                        break
            
        except Exception as e:
            print(f"    ⚠️  Could not update trends_id for {tool_path}: {e}")
    
    def tool_has_trends_id(self, data: Dict, tool_path: str) -> bool:
        """
        Check if a tool already has a trends_id.
        """
        try:
            # Navigate to the tool using the path
            path_parts = tool_path.split('.')
            current = data
            
            # Navigate through the path
            for part in path_parts[:-1]:
                if part.startswith('[') and part.endswith(']'):
                    # Array index
                    index = int(part[1:-1])
                    current = current[index]
                else:
                    # Object key
                    current = current[part]
            
            # Find the tool with matching name
            if 'tools' in current and isinstance(current['tools'], list):
                for tool in current['tools']:
                    if isinstance(tool, dict) and tool.get('name') == path_parts[-1]:
                        return tool.get('trends_id') is not None
            
            return False
            
        except Exception:
            return False
    
    def process_all_files(self):
        """
        Process all YAML files in the columns directory.
        """
        if not self.base_dir.exists():
            print(f"❌ Base directory not found: {self.base_dir}")
            return
        
        total_updated = 0
        total_tools = 0
        processed_files = 0
        
        # Get all subdirectories
        subdirs = [d for d in self.base_dir.iterdir() if d.is_dir()]
        print(f"Found {len(subdirs)} column directories")
        
        # Count total tools first for time estimation
        print("📊 Counting total tools for time estimation...")
        for subdir in subdirs:
            yaml_files = list(subdir.glob('*.yaml'))
            for yaml_file in yaml_files:
                try:
                    with open(yaml_file, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                    if data:
                        tools = self.extract_tool_names(data)
                        total_tools += len(tools)
                except Exception:
                    pass
        
        # Calculate estimated time
        estimated_seconds = total_tools * self.sleep_seconds
        estimated_minutes = estimated_seconds // 60
        estimated_hours = estimated_minutes // 60
        
        print(f"📈 Found {total_tools} total tools to process")
        print(f"⏱️  Estimated time: {estimated_hours}h {estimated_minutes % 60}m ({estimated_seconds}s)")
        print(f"😴 Sleep interval: {self.sleep_seconds} seconds between requests")
        print(f"💡 You can adjust sleep time by modifying the script or use Ctrl+C to stop and resume later")
        print()
        
        # Reset counters for actual processing
        total_updated = 0
        total_tools = 0
        processed_files = 0
        
        for subdir in subdirs:
            # Look for YAML files directly in the column directory
            yaml_files = list(subdir.glob('*.yaml'))
            print(f"\nProcessing {subdir.name} ({len(yaml_files)} files):")
            
            for yaml_file in yaml_files:
                updated, total = self.process_yaml_file(yaml_file)
                total_updated += updated
                total_tools += total
                processed_files += 1
        
        print(f"\n📊 Summary:")
        print(f"✅ Processed {processed_files} files")
        print(f"✅ Updated {total_updated}/{total_tools} tools with trends IDs")
        print(f"📈 Success rate: {(total_updated/total_tools*100):.1f}%" if total_tools > 0 else "N/A")

def main():
    extractor = SimpleTrendsIdExtractor()
    extractor.process_all_files()

if __name__ == "__main__":
    main()
