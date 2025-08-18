{{
  config(
    materialized='table'
  )
}}

SELECT 
    t.tool_id,
    t.tool_name,
    t.tool_string_key,
    s.column_name,
    s.section_name,
    s.row_name,
    t.status,
    t.started_year,
    t.peak_year,
    t.description,
    t.pros,
    t.cons,
    t.created_at,
    t.updated_at,
    
    -- Derived fields
    CASE 
        WHEN t.peak_year IS NULL THEN 'current'
        WHEN t.peak_year < EXTRACT(YEAR FROM NOW()) - 5 THEN 'legacy'
        WHEN t.peak_year < EXTRACT(YEAR FROM NOW()) - 2 THEN 'mature'
        ELSE 'modern'
    END as tool_era,
    
    -- Tool age
    CASE 
        WHEN t.started_year IS NOT NULL THEN EXTRACT(YEAR FROM NOW()) - t.started_year
        ELSE NULL
    END as tool_age_years,
    
    -- Pros and cons count
    array_length(t.pros, 1) as pros_count,
    array_length(t.cons, 1) as cons_count,
    
    -- Full architecture path
    s.column_name || ' > ' || s.section_name || ' > ' || s.row_name as architecture_path

FROM {{ ref('stg_tools') }} t
JOIN {{ ref('stg_structure') }} s ON t.tool_id = s.tool_id
