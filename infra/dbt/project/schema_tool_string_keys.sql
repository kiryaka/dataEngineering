-- Utility table for tracking tool string key population from Google Trends
-- This table tracks which tools have been attempted for string key lookup

CREATE TABLE IF NOT EXISTS tool_string_keys (
    id SERIAL PRIMARY KEY,
    tool_id INTEGER NOT NULL,
    tool_name VARCHAR(200) NOT NULL,
    string_key VARCHAR(200) UNIQUE,  -- The actual string key found (nullable until found)
    options TEXT[],                   -- Array of options tried from Google Trends
    tried BOOLEAN DEFAULT FALSE,      -- Whether this tool has been attempted
    attempts INTEGER DEFAULT 0,       -- Number of attempts made
    last_attempt TIMESTAMP,           -- When last attempt was made
    success BOOLEAN DEFAULT FALSE,    -- Whether string key was successfully found
    error_message TEXT,               -- Any error messages from failed attempts
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for efficient querying
CREATE INDEX idx_tool_string_keys_tool_id ON tool_string_keys(tool_id);
CREATE INDEX idx_tool_string_keys_tried ON tool_string_keys(tried);
CREATE INDEX idx_tool_string_keys_success ON tool_string_keys(success);
CREATE INDEX idx_tool_string_keys_last_attempt ON tool_string_keys(last_attempt);

-- Insert initial data for all tools (string_key and options will be NULL, tried will be FALSE)
INSERT INTO tool_string_keys (tool_id, tool_name)
SELECT tool_id, tool_name 
FROM raw_tools 
WHERE tool_string_key IS NULL OR tool_string_key = ''
ON CONFLICT (tool_id) DO NOTHING;

-- Add comment explaining the table purpose
COMMENT ON TABLE tool_string_keys IS 'Utility table for tracking Google Trends string key lookup attempts for tools';
COMMENT ON COLUMN tool_string_keys.string_key IS 'The actual string key found from Google Trends (nullable until found)';
COMMENT ON COLUMN tool_string_keys.options IS 'Array of options tried from Google Trends search';
COMMENT ON COLUMN tool_string_keys.tried IS 'Whether this tool has been attempted for string key lookup';
COMMENT ON COLUMN tool_string_keys.attempts IS 'Number of attempts made for this tool';
COMMENT ON COLUMN tool_string_keys.last_attempt IS 'When the last attempt was made';
COMMENT ON COLUMN tool_string_keys.success IS 'Whether string key was successfully found';
COMMENT ON COLUMN tool_string_keys.error_message IS 'Any error messages from failed attempts';
