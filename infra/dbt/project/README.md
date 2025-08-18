# Vibe Lab Tools - dbt Project

This dbt project manages the schema and data pipeline for our data platform tools architecture.

## 🏗️ **Project Structure**

```
models/
├── staging/
│   └── stg_tools.sql          # Raw tools data staging
├── marts/
│   └── dim_tools.sql          # Dimension table with business logic
└── schema.yml                  # Source definitions and tests

seeds/
└── raw_tools.csv              # Initial tools data

tests/
└── test_tools.sql             # Custom data quality tests
```

## 🚀 **Getting Started**

### **1. Install dbt**
```bash
pip install dbt-postgres
```

### **2. Configure Profile**
Update `profiles.yml` with your database connection details.

### **3. Run the Project**
```bash
# Install dependencies
dbt deps

# Run models
dbt run

# Run tests
dbt test

# Generate documentation
dbt docs generate
dbt docs serve
```

## 📊 **Data Models**

### **Schema Design Notes**
- `tool_string_key` is **nullable but unique** - this allows tools without Google Trends data
- NULL values indicate no trends data available or search failed
- When present, the string key must be unique across all tools

### **stg_tools**
- **Materialization**: View
- **Purpose**: Raw tools data staging
- **Source**: `raw_data.tools` table
- **Key features**: tool_string_key is nullable but unique when present

### **dim_tools**
- **Materialization**: Table
- **Purpose**: Business-ready tools dimension
- **Features**: 
  - Tool era classification (current, modern, mature, legacy)
  - Tool age calculations
  - Architecture path construction

## 🧪 **Testing**

### **Built-in Tests**
- `unique`: tool_id is unique
- `not_null`: Required fields are populated
- `accepted_values`: Status values are valid

### **Custom Tests**
- `test_tools.sql`: Validates architecture placement

## 📈 **Data Flow**

1. **Raw Data** → PostgreSQL table `tools`
2. **Staging** → `stg_tools` (view)
3. **Marts** → `dim_tools` (table with business logic)
4. **Testing** → Data quality validation
5. **Documentation** → Auto-generated schema docs

## 🔄 **Development Workflow**

1. **Make changes** to models
2. **Run tests** with `dbt test`
3. **Deploy** with `dbt run`
4. **Document** with `dbt docs generate`

## 📝 **Adding New Tools**

1. **Insert into raw table** or update seed file
2. **Run dbt** to process new data
3. **Verify tests pass**
4. **Check documentation** is updated
