FROM python:3.9-slim

# Install dbt and database adapters
RUN pip install --no-cache-dir \
    dbt-core \
    dbt-postgres \
    dbt-clickhouse \
    clickhouse-connect \
    clickhouse-driver \
    clickhouse-sqlalchemy \
    psycopg2-binary \
    pandas \
    numpy \
    requests

# Create app directory
WORKDIR /app

# Create necessary directories
RUN mkdir -p /app/profiles /app/project /app/dags /app/data /app/logs

# Keep container running
CMD ["tail", "-f", "/dev/null"]
