{{
  config(
    materialized='view'
  )
}}

SELECT 
    ('x' || substr(md5(tool_name), 1, 8))::bit(32)::int4 as tool_id,  -- Hash-based deterministic ID
    tool_name,
    -- Derive string_key from tool_name by stripping parentheses
    CASE 
        WHEN tool_name LIKE '%(%' THEN 
            split_part(tool_name, '(', 1)  -- Take part before first parenthesis
        ELSE 
            tool_name  -- Keep original if no parentheses
    END as tool_string_key,
    status,
    started_year,
    peak_year,
    description,
    -- Convert comma-separated text to PostgreSQL arrays
    string_to_array(pros, ',') as pros,
    string_to_array(cons, ',') as cons,
    created_at,
    updated_at
FROM (
    SELECT DISTINCT ON (tool_name) 
        tool_name,
        tool_string_key,
        status,
        started_year,
        peak_year,
        description,
        pros,
        cons,
        created_at,
        updated_at
    FROM {{ source('raw_data', 'raw_tools') }}
    ORDER BY tool_name, tool_id  -- Use original tool_id as tiebreaker
) AS unique_tools
