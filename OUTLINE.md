# BMC Prophet - Project Outline

## Team Name
CodeFlow

## Team Members
- Tharun Chunchu
- Vineela Mukkamala

## Focus Area
**Primary Focus Areas:**
- **Observability** - Real-time sensor monitoring with AI-enhanced insights
- **Agent Workflows** -AI-agent nlp based controller
- **Automation** - Self-triggering preventive actions and maintenance workflows
- **Resilience** - Predictive failure detection and auto-recovery mechanisms

**Secondary Focus:**
- **Efficiency** - AI-optimized thermal and power management

## Description of the Problem We're Addressing

Current BMC monitoring tools are **reactive** - they alert you when something has already broken, leading to costly downtime and emergency maintenance. Most solutions show graphs and logs but don't predict problems or take proactive action.

**Key Issues:**
1. Unexpected hardware failures causing expensive downtime
2. Complex, cryptic interfaces requiring specialized knowledge to interpret
3. Reactive monitoring instead of predictive maintenance
4. Manual intervention required for optimization and maintenance scheduling
5. Lost insights from historical patterns

## Features We Aim to Implement

### Core Features
- **Predictive Analytics**: ML models that forecast hardware failures in advance
- **Conversational AI Interface**: Natural language interaction with server infrastructure
  - Ask questions like "Which servers need attention this week?"
  - Get context-aware responses about server health
- **Autonomous Response System**: Self-healing actions triggered before problems occur
  - Smart fan control based on thermal predictions
  - Automatic maintenance scheduling during low-traffic periods
  - Workload migration away from servers showing failure signs

### Technical Implementation
- **Real-time Dashboard**: Live sensor monitoring with predictive overlays and health scores
- **ML Pipeline**: LSTM networks for time-series prediction + Isolation Forest for anomaly detection
- **Cross-Boot Intelligence**: Learning from patterns across multiple server lifecycles
- **Integration**: OpenBMC/Redfish API integration for hardware monitoring and control

### Future Scope
- **Mobile-responsive interface** for on-the-go monitoring
- **Slack/Discord bot integration** for team notifications
- **Historical analytics and reporting** for trend analysis

## Additional Context

**Why This Matters:**
Server infrastructure management is becoming increasingly complex, but tools haven't evolved past reactive monitoring. Our solution represents a shift toward **predictive, conversational, and autonomous** infrastructure management.

**Technical Approach:**
- Backend: FastAPI + Python
- ML/AI: TensorFlow + scikit-learn + OpenAI API
- Frontend: React + TypeScript
- Integration: Redfish REST API

**Business Impact:**
Prevent costly downtime, reduce manual monitoring, extend hardware lifespan, and make server management accessible to non-experts. 