# Google Trends ID Extraction Scripts

This directory contains scripts to automatically add Google Trends IDs to all tools in your data platform architecture YAML files.

## Overview

The process involves two steps:

1. **Add Trends ID Properties** - Adds `trends_id: null` to all tools in YAML files
2. **Extract Trends IDs** - Uses Google Trends API to find and populate the correct IDs

## Prerequisites

### For Node.js script:
- Node.js with ES modules support
- `js-yaml` package (already in package.json)

### For Python script:
- Python 3.6+
- Required packages (install with `pip install -r requirements.txt`):
  ```bash
  pip install -r requirements.txt
  ```

## Usage

### Step 1: Add Trends ID Properties

This script adds `trends_id: null` to all tools in your YAML files:

```bash
npm run add-trends-ids
```

**What it does:**
- Scans all YAML files in `src/data/columns/*/sections/`
- Adds `trends_id: null` property to every tool
- Preserves existing YAML structure and formatting

### Step 2: Extract Google Trends IDs

This script searches Google Trends for each tool and updates the YAML files:

```bash
npm run extract-trends-ids
```

**What it does:**
- Reads all YAML files with tools
- Searches Google Trends for each tool name
- Extracts the correct trends ID
- Updates the YAML files with the found IDs
- Includes rate limiting (1 second between requests)

## How It Works

### Trends ID Format

Google Trends IDs look like this:
- `m/0k4p` (for "Apache Kafka")
- `m/02pct` (for "PostgreSQL")
- `m/0j9m` (for "Hadoop")

### Search Strategy

The script uses Google Trends' autocomplete API to find the best match for each tool name. It:

1. Sends a search query to Google Trends
2. Gets back a list of suggestions
3. Extracts the `mid` (machine ID) from the best match
4. Updates the corresponding tool in the YAML file

### Rate Limiting

The script includes a 1-second delay between requests to be respectful to Google's servers and avoid being blocked.

## Output

After running both scripts, your YAML files will look like:

```yaml
tools:
  - name: "Apache Kafka"
    status: "active"
    started: 2011
    peak_year: "*"
    description: "Distributed streaming platform"
    pros: ["High throughput", "Scalable"]
    cons: ["Complex setup"]
    trends_id: "m/0k4p"  # ← This will be populated
```

## Troubleshooting

### Common Issues

1. **No trends ID found**: Some tools might not have Google Trends data
2. **Rate limiting**: If you get blocked, increase the delay in the Python script
3. **YAML parsing errors**: Check that your YAML files are valid

### Manual Override

If a tool doesn't get the correct trends ID automatically, you can:

1. Search manually on [Google Trends](https://trends.google.com)
2. Look at the URL when you select a topic
3. Extract the ID from the URL (e.g., `m/0k4p`)
4. Manually update the YAML file

## Example URLs

- Apache Kafka: https://trends.google.com/trends/explore?q=m/0k4p
- PostgreSQL: https://trends.google.com/trends/explore?q=m/02pct
- Hadoop: https://trends.google.com/trends/explore?q=m/0j9m

## Notes

- The script processes files in parallel but with rate limiting
- All changes are made in-place to your YAML files
- Make sure to commit your changes to version control
- Consider backing up your YAML files before running the scripts
