# Tool String Key Populator

This system populates `tool_string_key` values for tools using Google Trends data. It's designed to be robust, rate-limited, and error-resistant.

## Overview

The system consists of:
1. **PostgreSQL utility table** (`tool_string_keys`) to track lookup attempts
2. **Python script** (`populate-tool-string-keys.py`) that processes tools one by one
3. **Shell script** (`run-populator.sh`) to run the system with proper setup

## Setup

### 1. Create the utility table

First, create the `tool_string_keys` table in your database:

```bash
cd infra/dbt/project
psql -h localhost -p 5433 -U superset -d superset -f schema_tool_string_keys.sql
```

This will:
- Create the `tool_string_keys` table
- Insert initial records for all tools that need string keys
- Set up proper indexes for efficient querying

### 2. Install Python dependencies

```bash
pip3 install psycopg2-binary
```

### 3. Configure the system

Edit `populate-tool-string-keys.py` to adjust:
- Database connection settings
- Rate limiting parameters
- Daily attempt limits

## Usage

### Run the populator

```bash
cd scripts/tool-string-key-populator
chmod +x run-populator.sh
./run-populator.sh
```

### Manual execution

```bash
cd scripts/tool-string-key-populator
python3 populate-tool-string-keys.py
```

## How It Works

1. **Initialization**: Creates utility table and populates with all tools needing string keys
2. **Processing Loop**: 
   - Selects next untried tool
   - Calls Google Trends API (placeholder implementation)
   - Updates both utility table and main `raw_tools` table
   - Sleeps between requests (configurable)
3. **Error Handling**: Marks failed attempts and continues with next tool
4. **Rate Limiting**: Respects daily limits and sleeps between requests

## Configuration

Key settings in `populate-tool-string-keys.py`:

```python
CONFIG = {
    'sleep_between_requests': 60,      # Base sleep time (seconds)
    'sleep_jitter': 30,                # Random jitter (seconds)
    'max_daily_attempts': 100,         # Daily limit
    'max_retries': 3,                  # Retry attempts
    'retry_delay': 300,                # Retry delay (seconds)
}
```

## Database Schema

The `tool_string_keys` table tracks:

- `tool_id`: Reference to the tool
- `string_key`: The found string key (nullable until found)
- `options`: Array of options tried from Google Trends
- `tried`: Whether this tool has been attempted
- `attempts`: Number of attempts made
- `success`: Whether string key was successfully found
- `error_message`: Any error messages from failed attempts

## Google Trends Integration

**Current Status**: The script has placeholder/mock Google Trends integration.

**To implement real Google Trends API**:
1. Replace `get_google_trends_options()` method
2. Add proper API authentication
3. Implement rate limiting according to Google's terms
4. Handle API errors and quotas

## Monitoring

The script logs to:
- **Console**: Real-time progress
- **File**: `tool_string_key_populator.log` for persistent logging

## Safety Features

- **Rate Limiting**: Sleeps between requests to respect API limits
- **Error Handling**: Continues processing even if individual tools fail
- **Transaction Safety**: Database updates are atomic
- **Daily Limits**: Prevents hitting API quotas
- **Graceful Shutdown**: Handles Ctrl+C interruption

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check PostgreSQL is running
   - Verify connection parameters in script

2. **Table Not Found**
   - Run the schema creation script first
   - Check database name and schema

3. **Permission Denied**
   - Ensure user has proper database permissions
   - Check file permissions on scripts

### Logs

Check `tool_string_key_populator.log` for detailed error information and processing status.

## Next Steps

1. **Implement real Google Trends API** integration
2. **Add more sophisticated string key selection** logic
3. **Implement retry mechanisms** for failed API calls
4. **Add monitoring and alerting** for long-running processes
5. **Create dashboard** to track population progress
