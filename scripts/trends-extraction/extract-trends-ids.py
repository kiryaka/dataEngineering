#!/usr/bin/env python3
"""
Google Trends ID Extractor for Data Platform Tools

This script reads all YAML section files, searches for each tool using pytrends,
and extracts the correct Google Trends ID for each tool.
"""

import os
import yaml
import time
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests
from urllib.parse import quote_plus

class TrendsIdExtractor:
    def __init__(self, base_dir: str = "../src/data/columns"):
        self.base_dir = Path(base_dir)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
    def search_trends(self, query: str) -> Optional[str]:
        """
        Search Google Trends for a query and return the best matching ID.
        Uses the trends API endpoint to get search suggestions.
        """
        try:
            # Google Trends search API endpoint
            url = "https://trends.google.com/trends/api/autocomplete"
            params = {
                'hl': 'en-US',
                'tz': '-120',
                'req': json.dumps({
                    'restriction': {
                        'geo': {},
                        'time': 'today 12-m',
                        'complexKeywordsRestriction': {
                            'keyword': [{'type': 'BROAD', 'value': query}]
                        }
                    },
                    'keywordType': 'QUERY',
                    'metric': ['TOP', 'RISING'],
                    'trendinessSettings': {
                        'compareTime': 'today 12-m'
                    },
                    'requestOptions': {
                        'property': '',
                        'backend': 'IZG',
                        'category': 0
                    },
                    'language': 'en'
                })
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            # Remove the ")]}'" prefix from the response
            content = response.text
            if content.startswith(")]}'"):
                content = content[4:]
            
            data = json.loads(content)
            
            # Extract the best matching suggestion
            if 'default' in data and 'rankedList' in data['default']:
                for ranked_list in data['default']['rankedList']:
                    if 'rankedKeyword' in ranked_list:
                        for keyword in ranked_list['rankedKeyword']:
                            if 'topic' in keyword and 'mid' in keyword['topic']:
                                return keyword['topic']['mid']
            
            return None
            
        except Exception as e:
            print(f"  ❌ Error searching for '{query}': {e}")
            return None
    
    def get_trends_data(self, trends_id: str) -> Optional[Dict]:
        """
        Get detailed trends data for a specific ID.
        """
        try:
            url = "https://trends.google.com/trends/api/widgetdata/multiline"
            params = {
                'hl': 'en-US',
                'tz': '-120',
                'req': json.dumps({
                    'time': 'today 12-m',
                    'keyword': [{'geo': '', 'time': 'today 12-m', 'keyword': trends_id}],
                    'cat': 0
                }),
                'token': 'APP6_UEAAAAAY' + str(int(time.time() * 1000))[-6:],
                'tz': '-120'
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            # Remove the ")]}'" prefix
            content = response.text
            if content.startswith(")]}'"):
                content = content[4:]
            
            return json.loads(content)
            
        except Exception as e:
            print(f"  ❌ Error getting trends data for ID {trends_id}: {e}")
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
            
            for tool_name, tool_path in tools:
                print(f"  🔍 Searching for: {tool_name}")
                
                # Search for trends ID
                trends_id = self.search_trends(tool_name)
                
                if trends_id:
                    print(f"    ✅ Found ID: {trends_id}")
                    
                    # Update the tool in the data structure
                    self.update_tool_trends_id(data, tool_path, trends_id)
                    updated_count += 1
                else:
                    print(f"    ❌ No trends ID found")
                
                # Rate limiting to be respectful to Google
                time.sleep(1)
            
            # Write updated data back to file
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, default_flow_style=False, indent=2, width=120)
            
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
    extractor = TrendsIdExtractor()
    extractor.process_all_files()

if __name__ == "__main__":
    main()
