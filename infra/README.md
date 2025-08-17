# Docker Infrastructure

This directory contains the Docker setup for the Vibe Lab data platform infrastructure.

## Structure

```
infra/
├── docker-compose.yml          # Main orchestration file
├── build-arm64.sh             # Script to build ARM64 containers
├── README.md                  # This file
├── airflow/                   # Airflow service
│   ├── Dockerfile            # Airflow container definition
│   ├── config/               # Airflow configuration files
│   ├── data/                 # Airflow data (gitignored)
│   ├── logs/                 # Airflow logs (gitignored)
│   ├── plugins/              # Airflow plugins (gitignored)
│   └── dags/                 # Airflow DAGs (gitignored)
├── superset/                  # Superset service
│   ├── Dockerfile            # Superset container definition
│   ├── config/               # Superset configuration files
│   ├── data/                 # Superset data (gitignored)
│   └── logs/                 # Superset logs (gitignored)
├── dbt/                      # dbt service
│   ├── Dockerfile            # dbt container definition
│   ├── config/               # dbt profiles configuration
│   ├── data/                 # dbt data (gitignored)
│   ├── logs/                 # dbt logs (gitignored)
│   └── project/              # dbt project files
├── postgres/                  # PostgreSQL service data (gitignored)
│   ├── data/                 # Database files
│   └── logs/                 # Database logs
└── superset_db/              # Superset database data (gitignored)
    ├── data/                 # Database files
    └── logs/                 # Database logs
```

## Services

- **PostgreSQL**: Main database for Airflow metadata
- **Superset DB**: Dedicated database for Superset
- **Airflow**: Workflow orchestration platform
- **Superset**: Data visualization and BI platform
- **dbt**: Data transformation tool

## Quick Start

1. **Build ARM64 containers** (for Apple Silicon):
   ```bash
   cd infra
   chmod +x build-arm64.sh
   ./build-arm64.sh
   ```

2. **Start all services**:
   ```bash
   docker-compose up -d
   ```

3. **Access services**:
   - Airflow: http://localhost:8080 (admin/admin)
   - Superset: http://localhost:8088 (admin/admin)
   - PostgreSQL: localhost:5432
   - Superset DB: localhost:5433

## Data Persistence

All data, logs, and configurations are stored in local directories:
- **Data**: Persistent data for each service
- **Logs**: Service logs and debugging information
- **Configs**: Service configuration files
- **DAGs**: Airflow workflow definitions
- **Plugins**: Custom Airflow plugins

## Notes

- All data directories are gitignored to prevent committing sensitive data
- The setup is optimized for ARM64 (Apple Silicon) Macs
- Services use health checks to ensure proper startup order
- ClickHouse adapters are included for all services
