#!/usr/bin/env python3
"""
Generate dbt seed CSV from YAML architecture files

This script reads all YAML files from the architecture and creates a CSV file
suitable for dbt seeds with empty tool_string_key values initially.
"""

import os
import yaml
import csv
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

class ToolsSeedGenerator:
    def __init__(self, yaml_base_dir: str = "../../src/data/columns", output_file: str = "../../infra/dbt/project/seeds/raw_tools.csv"):
        self.yaml_base_dir = Path(yaml_base_dir)
        self.output_file = Path(output_file)
        self.tools = []
        self.tool_id_counter = 1
        
    def extract_tools_from_yaml(self, data: Dict, file_path: str) -> List[Dict]:
        """Extract all tools from a YAML file"""
        tools = []
        
        # Get section name from the YAML data
        section_name = data.get('section_name', 'unknown')
        
        def extract_recursive(obj, current_path="", row_name="", is_row_item=False):
            if isinstance(obj, dict):
                # Only extract as tool if:
                # 1. It has both pros and cons (actual tool data)
                # 2. Does NOT have a tools array (to avoid extracting containers)
                # 3. Is NOT a row item from the items array
                if (not is_row_item and 
                    'pros' in obj and 'cons' in obj and 'name' in obj and 'tools' not in obj):
                    # This is an actual tool with pros/cons (not a container)
                    tool_data = {
                        'tool_id': self.tool_id_counter,
                        'tool_name': obj['name'],
                                                        'tool_string_key': None,  # NULL initially
                        'column_name': self.extract_column_name(file_path),
                        'section_name': section_name,
                        'row_name': row_name if row_name else 'unknown',
                        'status': obj.get('status', 'active'),
                        'started_year': obj.get('started', ''),
                        'peak_year': obj.get('peak_year', ''),
                        'description': obj.get('description', ''),
                        'pros': self.format_array(obj.get('pros', [])),
                        'cons': self.format_array(obj.get('cons', [])),
                        'created_at': datetime.now().strftime('%Y-%m-%d'),
                        'updated_at': datetime.now().strftime('%Y-%m-%d')
                    }
                    tools.append(tool_data)
                    self.tool_id_counter += 1
                elif 'tools' in obj and isinstance(obj['tools'], list):
                    # This is a container with tools array - process the tools
                    for tool in obj['tools']:
                        if isinstance(tool, dict) and 'name' in tool:
                            # Extract tool data
                            tool_data = {
                                'tool_id': self.tool_id_counter,
                                'tool_name': tool['name'],
                                'tool_string_key': None,  # NULL initially
                                'column_name': self.extract_column_name(file_path),
                                'section_name': section_name,
                                'row_name': row_name if row_name else 'unknown',
                                'status': tool.get('status', 'active'),
                                'started_year': tool.get('started', ''),
                                'peak_year': None if tool.get('peak_year') == '*' else tool.get('peak_year', ''),
                                'description': tool.get('description', ''),
                                'pros': self.format_array(tool.get('pros', [])),
                                'cons': self.format_array(tool.get('cons', [])),
                                'created_at': datetime.now().strftime('%Y-%m-%d'),
                                'updated_at': datetime.now().strftime('%Y-%m-%d')
                            }
                            tools.append(tool_data)
                            self.tool_id_counter += 1
                
                # Recursively process all object properties
                for key, value in obj.items():
                    if key == 'items' and isinstance(value, list):
                        # Process items array - these are row categories, not tools
                        for item in value:
                            if isinstance(item, dict) and 'name' in item:
                                # Use the item name as row_name and process its tools
                                # Mark this as a row item to prevent extraction as tool
                                extract_recursive(item, current_path, item['name'], is_row_item=True)
                            else:
                                extract_recursive(item, current_path, row_name, is_row_item=True)
                    elif key not in ['tools', 'pros', 'cons']:  # Skip processing tool-related arrays
                        new_path = f"{current_path}.{key}" if current_path else key
                        extract_recursive(value, new_path, row_name, is_row_item)
                    
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    new_path = f"{current_path}[{i}]" if current_path else f"[{i}]"
                    extract_recursive(item, new_path, row_name, is_row_item)
        
        extract_recursive(data)
        return tools
    
    def extract_column_name(self, file_path: str) -> str:
        """Extract column name from file path"""
        # Path format: .../columns/storage/security.yaml
        parts = Path(file_path).parts
        if 'columns' in parts:
            idx = parts.index('columns')
            if idx + 1 < len(parts):
                return parts[idx + 1]
        return 'unknown'
    
    def format_array(self, arr: List) -> str:
        """Format array as comma-separated text for string_to_array conversion"""
        if not arr:
            return ''
        # Format as simple comma-separated values - let CSV writer handle quoting
        formatted = []
        for item in arr:
            if isinstance(item, str):
                # Don't wrap in quotes - let CSV writer handle it
                formatted.append(item)
            else:
                formatted.append(str(item))
        return ','.join(formatted)
    
    def process_yaml_file(self, file_path: Path) -> int:
        """Process a single YAML file and extract tools"""
        try:
            print(f"Processing: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if not data:
                print(f"  ⚠️  Empty or invalid YAML file")
                return 0
            
            file_tools = self.extract_tools_from_yaml(data, str(file_path))
            self.tools.extend(file_tools)
            
            print(f"  ✅ Extracted {len(file_tools)} tools")
            return len(file_tools)
            
        except Exception as e:
            print(f"  ❌ Error processing {file_path}: {e}")
            return 0
    
    def process_all_files(self):
        """Process all YAML files in the columns directory"""
        if not self.yaml_base_dir.exists():
            print(f"❌ YAML base directory not found: {self.yaml_base_dir}")
            return
        
        print(f"🔍 Scanning YAML files in: {self.yaml_base_dir}")
        
        total_tools = 0
        processed_files = 0
        
        # Get all subdirectories (storage, enablers, etl, etc.)
        subdirs = [d for d in self.yaml_base_dir.iterdir() if d.is_dir()]
        print(f"Found {len(subdirs)} column directories: {[d.name for d in subdirs]}")
        
        for subdir in subdirs:
            # Look for YAML files directly in the column directory
            yaml_files = list(subdir.glob('*.yaml'))
            print(f"\nProcessing {subdir.name} ({len(yaml_files)} files):")
            
            for yaml_file in yaml_files:
                tools_count = self.process_yaml_file(yaml_file)
                total_tools += tools_count
                processed_files += 1
        
        print(f"\n📊 Summary:")
        print(f"✅ Processed {processed_files} files")
        print(f"✅ Extracted {total_tools} tools")
    
    def generate_csv(self):
        """Generate the CSV file for dbt seeds"""
        if not self.tools:
            print("❌ No tools to export")
            return
        
        # Ensure output directory exists
        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Define CSV headers
        headers = [
            'tool_id', 'tool_name', 'tool_string_key', 'column_name', 'section_name', 
            'row_name', 'status', 'started_year', 'peak_year', 'description', 
            'pros', 'cons', 'created_at', 'updated_at'
        ]
        
        # Write CSV file
        with open(self.output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            
            for tool in self.tools:
                writer.writerow(tool)
        
        print(f"\n💾 CSV generated: {self.output_file}")
        print(f"📊 Total tools exported: {len(self.tools)}")
        
        # Show sample of exported data
        print(f"\n📋 Sample exported tools:")
        for i, tool in enumerate(self.tools[:5]):
            print(f"  {i+1}. {tool['tool_name']} ({tool['column_name']}/{tool['section_name']}/{tool['row_name']})")
        
        if len(self.tools) > 5:
            print(f"  ... and {len(self.tools) - 5} more tools")

def main():
    print("🚀 Vibe Lab Tools - dbt Seed Generator")
    print("=" * 50)
    
    generator = ToolsSeedGenerator()
    
    # Process all YAML files
    generator.process_all_files()
    
    # Generate CSV
    generator.generate_csv()
    
    print("\n✅ Seed generation complete!")
    print("\n💡 Next steps:")
    print("  1. Review the generated CSV file")
    print("  2. Run 'dbt seed' to load the data")
    print("  3. Run 'dbt run' to build the models")
    print("  4. Run 'dbt test' to validate the data")

if __name__ == "__main__":
    main()
