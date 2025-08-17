FROM apache/superset:3.0.1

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
    dbt-core \
    dbt-postgres \
    dbt-clickhouse \
    # Additional database drivers
    psycopg2-binary \
    # Additional useful packages
    pandas \
    numpy \
    requests \
    && pip cache purge

USER superset
