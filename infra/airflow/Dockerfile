FROM apache/airflow:2.9.1-python3.9-pg

# Ensure ARM64 compatibility
ARG TARGETPLATFORM
ARG BUILDPLATFORM
RUN echo "I am running on $BUILDPLATFORM, building for $TARGETPLATFORM"

USER root

# Install ClickHouse adapters and other useful packages
RUN pip install --no-cache-dir \
    clickhouse-connect \
    clickhouse-driver \
    clickhouse-sqlalchemy \
    # dbt integration
    apache-airflow-providers-dbt-cloud \
    apache-airflow-providers-dbt-core \
    # Database providers
    apache-airflow-providers-postgres \
    apache-airflow-providers-clickhouse \
    # Superset integration
    apache-airflow-providers-http \
    # Additional useful packages
    pandas \
    numpy \
    requests \
    && pip cache purge

USER airflow
