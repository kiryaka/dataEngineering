FROM apache/airflow:3.0.4

# Ensure ARM64 compatibility
ARG TARGETPLATFORM
ARG BUILDPLATFORM
RUN echo "I am running on $BUILDPLATFORM, building for $TARGETPLATFORM"

# Install only essential packages that don't require compilation
USER airflow
RUN pip install --no-cache-dir \
    clickhouse-driver \
    pandas \
    numpy \
    requests \
    && pip cache purge
