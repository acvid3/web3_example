#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🐳 Docker Container Rebuild Script${NC}\n"

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

# Determine which compose command to use
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    COMPOSE_CMD="docker-compose"
fi

echo -e "${YELLOW}🛑 Stopping existing containers...${NC}"
$COMPOSE_CMD down

echo -e "${YELLOW}🗑️  Removing old images...${NC}"
docker rmi chainwallet_api-web3-api 2>/dev/null || true

echo -e "${YELLOW}🔨 Building Docker image...${NC}"
$COMPOSE_CMD build --no-cache

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to build Docker image${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker image built successfully${NC}\n"

echo -e "${GREEN}🚀 Starting containers...${NC}"
$COMPOSE_CMD up -d

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to start containers${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Containers started${NC}\n"

# Wait a bit for the server to start
echo -e "${YELLOW}⏳ Waiting for server to be ready...${NC}"
sleep 3

# Check if server is running
if curl -s http://127.0.0.1:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Server is running!${NC}\n"
    echo -e "${GREEN}📍 API: http://127.0.0.1:8000${NC}"
    echo -e "${GREEN}📚 Swagger UI: http://127.0.0.1:8000/docs${NC}"
    echo -e "${GREEN}❤️  Health: http://127.0.0.1:8000/health${NC}\n"
    echo -e "${YELLOW}To view logs: ${COMPOSE_CMD} logs -f${NC}"
    echo -e "${YELLOW}To stop: ${COMPOSE_CMD} down${NC}"
else
    echo -e "${YELLOW}⚠️  Server might still be starting. Check logs with: ${COMPOSE_CMD} logs${NC}"
fi
