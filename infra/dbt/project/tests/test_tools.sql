-- Custom test: Check that all tools have valid architecture placement
SELECT 
    tool_id,
    tool_name,
    column_name,
    section_name,
    row_name
FROM {{ ref('dim_tools') }}
WHERE 
    column_name IS NULL 
    OR section_name IS NULL 
    OR row_name IS NULL
    OR column_name = ''
    OR section_name = ''
    OR row_name = ''

-- This test should return 0 rows if all tools have valid placement
