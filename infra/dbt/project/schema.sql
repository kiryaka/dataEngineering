-- PostgreSQL schema for vibe-lab tools
-- This creates the tools table that our dbt models will use

CREATE TABLE IF NOT EXISTS tools (
    tool_id SERIAL PRIMARY KEY,                   -- auto-increment unique identifier
    tool_name VARCHAR(200) NOT NULL,              -- display name (e.g., "dbt")
    tool_string_key VARCHAR(200) UNIQUE,          -- searchable name (e.g., "data build tool") - nullable but unique
    
    -- Architecture placement (just text fields)
    column_name VARCHAR(100) NOT NULL,            -- 'storage', 'etl', 'analysis', etc.
    section_name VARCHAR(100) NOT NULL,           -- 'data_warehouse', 'cleansing', etc.
    row_name VARCHAR(100) NOT NULL,               -- 'relational_databases', 'streaming_datbs', etc.
    
    -- Tool metadata
    status VARCHAR(50) NOT NULL,                  -- 'active', 'deprecated', 'legacy'
    started_year INTEGER,                         -- when tool was introduced
    peak_year VARCHAR(10),                        -- peak year or '*' for current
    description TEXT,                             -- tool description
    
    -- Pros and cons as text arrays
    pros TEXT,                                    -- will be cast to array
    cons TEXT,                                    -- will be cast to array
    
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for common queries
CREATE INDEX idx_tools_column_name ON tools(column_name);
CREATE INDEX idx_tools_section_name ON tools(section_name);
CREATE INDEX idx_tools_row_name ON tools(row_name);
CREATE INDEX idx_tools_status ON tools(status);
CREATE INDEX idx_tools_started_year ON tools(started_year);

-- Add comment explaining the nullable but unique constraint
COMMENT ON COLUMN tools.tool_string_key IS 'Searchable string key - nullable but unique. NULL means no Google Trends data available.';

-- Add some sample data
INSERT INTO tools (
    tool_name, 
    tool_string_key, 
    column_name, 
    section_name, 
    row_name, 
    status, 
    started_year, 
    peak_year, 
    description, 
    pros, 
    cons
) VALUES 
    ('PostgreSQL', 'postgresql', 'storage', 'data_warehouse', 'relational_databases', 'active', 1996, '*', 'Open source relational database', ARRAY['ACID compliant', 'Open source', 'Extensible'], ARRAY['Complex setup', 'Limited scalability']),
    ('dbt', 'data build tool', 'etl', 'cleansing', 'data_tools', 'active', 2016, '*', 'Data build tool for analytics engineering', ARRAY['SQL-based', 'Version control', 'Testing'], ARRAY['Learning curve', 'SQL only']);

-- Grant permissions (adjust as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON tools TO your_user;
