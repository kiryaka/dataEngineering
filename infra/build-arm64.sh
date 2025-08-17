#!/bin/bash

# Build and run ARM64-native containers for Apple Silicon
echo "🚀 Building ARM64-native containers for Apple Silicon..."

# Set Docker to use buildx for multi-platform builds
export DOCKER_BUILDKIT=1

# Build Airflow container for ARM64
echo "📦 Building Airflow container for ARM64..."
docker buildx build --platform linux/arm64 -t vibe-lab-airflow:arm64 ./airflow

# Build Superset container for ARM64  
echo "📦 Building Superset container for ARM64..."
docker buildx build --platform linux/arm64 -t vibe-lab-superset:arm64 ./superset

echo "✅ ARM64 containers built successfully!"
echo ""
echo "🔧 To run the services:"
echo "   cd infra && docker-compose up -d"
echo ""
echo "📊 Services will be available at:"
echo "   - Airflow: http://localhost:8080 (admin/admin)"
echo "   - Superset: http://localhost:8088 (admin/admin)"
echo "   - PostgreSQL: localhost:5432"
echo "   - Superset DB: localhost:5433"
