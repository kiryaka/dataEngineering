{{
  config(
    materialized='view'
  )
}}

SELECT 
    ROW_NUMBER() OVER () as structure_id,
    ('x' || substr(md5(tool_name), 1, 8))::bit(32)::int4 as tool_id,  -- Same hash function as stg_tools
    column_name,
    section_name,
    row_name
FROM {{ source('raw_data', 'raw_tools') }}
