#!/bin/bash

echo "🚀 Starting BMC Prophet Application..."

# Kill existing processes on required ports
echo "🧹 Cleaning up existing processes..."
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:5000 | xargs kill -9 2>/dev/null || true
lsof -ti:5001 | xargs kill -9 2>/dev/null || true

# Additional cleanup for process names
pkill -f "npm start" 2>/dev/null || true
pkill -f "mock_redfish_server" 2>/dev/null || true
pkill -f "main.py" 2>/dev/null || true
pkill -f "node" 2>/dev/null || true

sleep 3

echo "📱 Starting React Frontend..."
cd  frontend && npm start &
echo "🔧 Starting Mock Redfish Server 1..."
python3 bmc_prophet/mock_redfish_server.py &

echo "🔧 Starting Mock Redfish Server 2..."
python3 bmc_prophet/mock_redfish_server_1.py &

echo "🚀 Starting BMC Prophet Backend..."
python3 bmc_prophet/main.py &

echo ""
echo "✅ All services started successfully!"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔌 Backend API: http://localhost:8000"
echo "🔌 Mock Server 1: http://localhost:5000"
echo "🔌 Mock Server 2: http://localhost:5001"
echo ""
echo "To stop all services, run: pkill -f 'npm start' && pkill -f 'mock_redfish_server' && pkill -f 'main.py'"
echo "" 