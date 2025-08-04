import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import './App.css';

import Navigation from './components/Navigation';
import Overview from './pages/Overview';
import IngestPage from './pages/IngestPage';
import AlertsPage from './pages/AlertsPage';
import ActionsPage from './pages/ActionsPage';
import ManualActionsPage from './pages/ManualActionsPage';
import MLDashboard from './pages/MLDashboard';
import LoadingSpinner from './components/LoadingSpinner';
import Chatbot from './components/Chatbot';
import useBMCData from './hooks/useBMCData';

function App() {
  const { data, totals, loading, error, refreshData, lastRefresh } = useBMCData(10000, 15000);
  const [isChatbotOpen, setIsChatbotOpen] = useState(false);

  if (loading) {
    return (
      <div className="App">
        <div className="loading-screen">
          <h1>BMC Prophet Dashboard</h1>
          <div className="loading-content">
            <LoadingSpinner size="lg" color="white" />
            <h2>Loading BMC Data...</h2>
            <p>Please wait while we fetch the latest sensor data and alerts.</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="App">
        <div className="error-screen">
          <h1>BMC Prophet Dashboard</h1>
          <div className="error-content">
            <h2>Error Loading Data</h2>
            <p>{error}</p>
            <p>Please check that the backend server is running on port 8000.</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <Router>
      <div className="App">
        <Navigation 
          ingestCount={totals.ingest}
          alertsCount={totals.alerts}
          actionsCount={totals.actions}
          lastRefresh={lastRefresh}
          isRefreshing={loading}
          onManualRefresh={refreshData}
          onOpenChatbot={() => setIsChatbotOpen(true)}
        />
        
        <main className="main-content">
          <Routes>
            <Route 
              path="/" 
              element={
                <Overview 
                  ingest={data.ingest} 
                  alerts={data.alerts} 
                  actions={data.actions}
                  totals={totals}
                />
              } 
            />
            <Route 
              path="/ingest" 
              element={<IngestPage ingest={data.ingest} />} 
            />
            <Route 
              path="/alerts" 
              element={<AlertsPage alerts={data.alerts} />} 
            />
            <Route 
              path="/actions" 
              element={<ActionsPage actions={data.actions} />} 
            />
            <Route 
              path="/manual-actions" 
              element={<ManualActionsPage data={data.ingest} onActionExecuted={refreshData} />} 
            />
            <Route 
              path="/ml-dashboard" 
              element={<MLDashboard />} 
            />
          </Routes>
        </main>

        <Chatbot 
          isOpen={isChatbotOpen} 
          onClose={() => setIsChatbotOpen(false)} 
        />
        
     
      </div>
    </Router>
  );
}

export default App;
