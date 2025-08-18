#!/bin/bash

# Tool String Key Populator Runner
# This script sets up and runs the tool string key population process

set -e

echo "🚀 Tool String Key Populator"
echo "============================="

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "❌ Python is required but not installed"
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking required packages..."
if ! python -c "import psycopg2" &> /dev/null; then
    echo "❌ psycopg2 is required but not installed"
    echo "💡 Install with: conda install psycopg2"
    exit 1
fi

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "📁 Script directory: $SCRIPT_DIR"
echo ""

# The script will automatically create and populate the utility table if needed
echo "🔍 Database connection will be tested by the script..."

echo ""
echo "✅ All checks passed!"
echo ""
echo "🚀 Starting tool string key population process..."
echo "💡 This will run continuously until all tools are processed"
echo "💡 Press Ctrl+C to stop the process"
echo ""

# Run the populator
python populate-tool-string-keys.py

echo ""
echo "✅ Tool string key population process completed!"
