#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Starting BNB Chain Wallet API...${NC}\n"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8+${NC}"
    exit 1
fi

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to create virtual environment${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ Virtual environment created${NC}\n"
fi

# Activate virtual environment
echo -e "${YELLOW}🔧 Activating virtual environment...${NC}"
source venv/bin/activate

# Upgrade pip
echo -e "${YELLOW}⬆️  Upgrading pip...${NC}"
pip install --upgrade pip --quiet

# Install/upgrade dependencies
echo -e "${YELLOW}📥 Installing dependencies...${NC}"
pip install -r requirements.txt --quiet

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to install dependencies${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Dependencies installed${NC}\n"

# Check if .env file exists (optional)
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found (optional - BSCScan API key)${NC}"
    echo -e "${YELLOW}   You can create .env file with: BSCSCAN_API_KEY=your_key${NC}\n"
fi

# Start the server
echo -e "${GREEN}🌟 Starting FastAPI server...${NC}"
echo -e "${GREEN}📍 Server will be available at: http://127.0.0.1:8000${NC}"
echo -e "${GREEN}📚 Swagger UI: http://127.0.0.1:8000/docs${NC}"
echo -e "${GREEN}❤️  Health check: http://127.0.0.1:8000/health${NC}\n"
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}\n"

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
