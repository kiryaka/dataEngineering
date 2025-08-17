# Scripts

This folder contains utility scripts for the Vibe Lab project.

## generate-architecture-overview.js

Automatically generates a comprehensive overview of the data platform architecture by reading all YAML files from `src/data/columns/`.

### Usage

```bash
npm run generate-overview
```

### What it does

1. **Scans** all column directories (`enablers`, `etl`, `storage`, `analysis`, `reporting`)
2. **Reads** all YAML section files in each column
3. **Extracts** tool information including status, years, descriptions, pros/cons
4. **Generates** a comprehensive Markdown overview
5. **Outputs** to `ai-context/architecture-overview.md`

### Features

- **Automatic parsing** of both simple items and detailed tool objects
- **Status icons** (🔥✅🚀⚠️) for tool popularity/status
- **Year ranges** (start → peak) for each tool
- **Complete tool details** including descriptions, pros, and cons
- **Timestamp** showing when the overview was generated
- **Error handling** for malformed YAML files

### Output Format

The generated overview includes:
- All 5 columns with their sections
- Detailed tool information with status indicators
- Technical implementation details
- Responsive design features
- Styling information

### When to use

- **Before major changes** to understand current architecture
- **For documentation** and project overviews
- **AI context** when working with the codebase
- **Team onboarding** to understand the full scope
- **Architecture reviews** and planning sessions

### Dependencies

- `js-yaml` - For parsing YAML files
- Node.js built-in modules (`fs`, `path`, `url`)
