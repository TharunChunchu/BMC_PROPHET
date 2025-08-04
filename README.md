# 🔥 BMC Prophet - A professional-grade BMC management system 


**AI-Powered Predictive Infrastructure Health Assistant**


![React](https://img.shields.io/badge/React-18-blue.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-5-blue.svg) 
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-3-blue.svg)

---

## 🎯 **Features**
- **📊 Automation** - Self-triggering preventive actions and maintenance workflows
- **📊 Real-time Monitoring** - Live sensor data 
- **🤖 AI agent** - Action enabled intelligent infrastructure analysis
- **🔄 Live Data Pipeline** - Direct integration with BMC/Redfish APIs

- **⚡ High Performance** - Optimized React components with TypeScript
- **🌟 Modern Glassy UI** - Professional glassmorphism design with smooth animations

---

## 🚀 **Quick Start**

### **One-Command Setup**
```bash
# Install dependencies and start everything
./start.sh
```

**That's it!** Open http://localhost:3000 and enjoy your professional BMC dashboard.

### **Manual Setup**
```bash

./start.sh

```

---

## 🏗️ **Architecture**

```
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   React Frontend    │    │   FastAPI Backend   │    │  Mock Sensor API    │
│   (Port 3000)       │◄──►│   (Port 8000)       │◄──►│   (Port 2444)       │
│                     │    │                     │    │                     │
│ • Glassy UI         │    │ • WebSocket Streaming│    │ • Redfish Simulation│
│ • Real-time Updates │    │ • AI Chat Engine    │    │ • Realistic Data    │
│ • TypeScript        │    │ • API Management    │    │ • Sensor Endpoints  │
│ • Tailwind CSS     │    │ • Data Processing   │    │ • Control Actions   │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
```

---

## 📁 **Project Structure**

```
Main_repo/
├── 🎨 frontend/                     # React TypeScript Frontend
│   ├── src/
│   │   ├── App.tsx                  # Main dashboard component
│   │   ├── index.tsx                # React entry point
│   │   ├── index.css                # Tailwind + custom styles
│   │   └── types.ts                 # TypeScript definitions
│   ├── public/index.html            # HTML template
│   ├── tailwind.config.js           # Tailwind configuration
│   └── package.json                 # React dependencies
│
|-|bmc_prophet/
    ├── api/                        # FastAPI endpoints
    │   └── ingest.py
    ├── agents/
    │   ├── base.py                 # Agent interface
    │   └── redfish_wrapper.py      # Stateful Redfish client
    ├── automation/
    │   └── rule_engine.py          # Rule matching engine
    ├── connections/
    │   └── manager.py              # BMC connection manager
    ├── config/
    │   ├── observability.yaml
    │   ├── actions.yaml
    │   ├── resilience.yaml
    │   ├── connections.yaml
    │   └── mappings.yaml
    ├── observability/
    │   ├── sensors.py              # Sensor definitions
    │   ├── detectors.py            # Failure detectors
    ├── resilience/
    │   └── retry_manager.py
    ├── storage/
    │   └── timeseries.py           # RedisTimeSeries/SQLite abstraction
    ├── main.py                     # FastAPI app entrypoint
    ├── requirements.txt
    └── README.md
├── ⚡ start.sh                      # One-command startup
└── 📖 README.md                     # This file
```

---

## 🎨 **UI Features**

### **Professional Glassmorphism Design**
- **Glass Cards** - Translucent panels with backdrop blur
- **Smooth Animations** - Fluid transitions and hover effects  
- **Modern Typography** - Inter font with perfect spacing
- **Color Coding** - Intuitive status indicators
- **Responsive Layout** - Mobile-first design approach

### **Interactive Components**
- **Live Metrics Grid** - Real-time system overview
- **System Health Cards** - Detailed per-server monitoring
- **AI Chat Interface** - Natural language infrastructure queries
- **Search & Filter** - Fast system discovery
- **WebSocket Status** - Live connection indicators

### **Visual Elements**
- **Status Indicators** - Animated health dots
- **Progress Bars** - Smooth health score visualization
- **Floating Elements** - Subtle animation effects
- **Gradient Text** - Beautiful color transitions
- **Custom Scrollbars** - Styled scroll experience

---


### **AI Chat Examples**
```
👤 "What's the status of all servers?"
🤖 "📊 System Status: 3 healthy, 1 warning, 0 critical systems. 
    🌡️ Average temperature: 52.3°C."

👤 "Which server is running hottest?"
🤖 "🌡️ Hottest system: Server-02 at 67.2°C. 
    Still within acceptable range but monitoring closely."

```

## 🔧 **Development**

### **Frontend Development**
```bash
cd frontend
npm start                    # Start React dev server
npm run build               # Build for production
npm test                    # Run tests
```

### **Backend Development**
```bash
python bmc_prophet/main.py           # Start FastAPI server
# API docs available at http://localhost:8000/docs
```

---

## 🎯 **Key Technologies**

### **Frontend Stack**
- **React 18** - Latest React with concurrent features
- **TypeScript 5** - Full type safety and intellisense
- **Tailwind CSS 3** - Utility-first styling framework
- **Heroicons** - Beautiful SVG icon library
- **React Hot Toast** - Elegant notification system
- **Framer Motion** - Smooth animations (ready for use)

### **Backend Stack**
- **FastAPI** - High-performance async API framework
- **Uvicorn** - Lightning-fast ASGI server

### **Integration**
- **Redfish API** - Standard BMC management protocol
---

### **Environment Variables**
```bash
# Backend Configuration
MOCK_SENSOR_URL=https://localhost:2444
API_PORT=8000
LOG_LEVEL=info

# Frontend Configuration  
REACT_APP_API_URL=http://localhost:8000
```

---

## 🎓 **Use Cases**

### **Enterprise Infrastructure**
- **Data Center Monitoring** - Real-time server health tracking
- **Thermal Management** - Proactive cooling optimization
- **Power Efficiency** - Energy consumption analysis
- **Predictive Maintenance** - AI-driven failure prevention
---

## 🔮 **Future Enhancements**

- **📈 Advanced Analytics** - Machine learning predictions
- **🔔 Alert System** - Email/Slack notifications  
- **📊 Historical Data** - Time-series database integration
- **🌍 Multi-Site Support** - Distributed infrastructure management
- **🔒 Authentication** - User management and RBAC
- **📱 Mobile App** - Native iOS/Android applications
- **📊 State Management ui** - Device and Sensor and all Config Controller from ui

---


## 🎉 **Get Started Now**

```bash 
git clone <repository>
cd repository
./start.sh
```

**Open http://localhost:3000 and experience the future of infrastructure management!**

