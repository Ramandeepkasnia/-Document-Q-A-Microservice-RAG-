#!/bin/bash

################################################################################
# Setup script for RAG Document Q&A Microservice
#
# This script automates the entire setup process:
# 1. Python environment validation
# 2. Virtual environment creation
# 3. Dependency installation
# 4. Environment configuration
# 5. Database initialization
# 6. Service startup
################################################################################

set -e  # Exit on error

echo "🚀 RAG Document Q&A Microservice - Setup Script"
echo "================================================"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check Python version
echo "📌 Step 1: Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.10+${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo -e "${GREEN}✅ Found Python $PYTHON_VERSION${NC}"

# Step 2: Create virtual environment
echo ""
echo "📌 Step 2: Creating virtual environment..."
if [ -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment already exists. Skipping creation.${NC}"
else
    python3 -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Step 3: Activate virtual environment
echo ""
echo "📌 Step 3: Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✅ Virtual environment activated${NC}"

# Step 4: Upgrade pip
echo ""
echo "📌 Step 4: Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✅ Pip upgraded${NC}"

# Step 5: Install dependencies
echo ""
echo "📌 Step 5: Installing dependencies..."
echo "   This may take a few minutes (downloading models)..."
pip install -r requirements.txt
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Step 6: Setup environment variables
echo ""
echo "📌 Step 6: Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file from template${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env to add your OPENAI_API_KEY if available${NC}"
else
    echo -e "${YELLOW}⚠️  .env file already exists. Skipping.${NC}"
fi

# Step 7: Create necessary directories
echo ""
echo "📌 Step 7: Creating necessary directories..."
mkdir -p chroma_db
mkdir -p uploads
echo -e "${GREEN}✅ Directories created${NC}"

# Step 8: Display next steps
echo ""
echo "================================================"
echo -e "${GREEN}✅ Setup completed successfully!${NC}"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file if you have an OpenAI API key:"
echo "   nano .env"
echo ""
echo "2. Start the service:"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "3. Or run directly:"
echo "   source venv/bin/activate"
echo "   python -m app.main"
echo ""
echo "4. Access API documentation:"
echo "   http://localhost:8000/docs"
echo ""
echo "5. Test with curl:"
echo "   curl http://localhost:8000/health"
echo ""
echo "================================================"