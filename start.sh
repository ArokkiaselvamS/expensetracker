#!/bin/bash
# BillScan - Startup Script
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"

echo ""
echo "╔══════════════════════════════════════╗"
echo "║     BillScan - Bill Extractor        ║"
echo "╚══════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required. Please install it first."
    exit 1
fi

# Install backend dependencies
echo "📦 Installing backend dependencies..."
pip install fastapi "uvicorn[standard]" python-multipart SQLAlchemy pydantic pdfplumber pdf2image Pillow pytesseract anthropic --break-system-packages -q

# Check ANTHROPIC_API_KEY
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "⚠️  WARNING: ANTHROPIC_API_KEY is not set."
    echo "   Set it with: export ANTHROPIC_API_KEY=your_key_here"
    echo "   The app will start but invoice extraction will fail without it."
    echo ""
fi

# Build frontend if needed
if [ ! -d "$FRONTEND_DIR/build" ]; then
    echo "🔨 Building frontend..."
    cd "$FRONTEND_DIR"
    npm install -q
    npm run build
    cd "$SCRIPT_DIR"
fi

echo ""
echo "🚀 Starting BillScan server on http://localhost:8000"
echo "   Press Ctrl+C to stop"
echo ""

cd "$BACKEND_DIR"
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
