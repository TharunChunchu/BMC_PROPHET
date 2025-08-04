import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import RefreshTimer from './RefreshTimer';

interface NavigationProps {
  ingestCount: number;
  alertsCount: number;
  actionsCount: number;
  lastRefresh: number;
  isRefreshing?: boolean;
  onManualRefresh?: () => void;
  onOpenChatbot?: () => void;
}

const Navigation: React.FC<NavigationProps> = ({ ingestCount, alertsCount, actionsCount, lastRefresh, isRefreshing = false, onManualRefresh, onOpenChatbot }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  return (
    <nav className="sidebar">
      <div className="sidebar-header">
        <h2>BMC Prophet</h2>
        <p>Dashboard</p>
      </div>
      
      <div className="nav-links">
        <button 
          onClick={() => navigate('/')}
          className={`nav-link ${isActive('/') ? 'active' : ''}`}
        >
          📊 Overview
        </button>
        
        <button 
          onClick={() => navigate('/ingest')}
          className={`nav-link ${isActive('/ingest') ? 'active' : ''}`}
        >
          📥 Data Ingestion
          <span className="nav-badge">{ingestCount}</span>
        </button>
        
        <button 
          onClick={() => navigate('/alerts')}
          className={`nav-link ${isActive('/alerts') ? 'active' : ''}`}
        >
          ⚠️ Alerts
          <span className="nav-badge alert">{alertsCount}</span>
        </button>
        
        <button 
          onClick={() => navigate('/actions')}
          className={`nav-link ${isActive('/actions') ? 'active' : ''}`}
        >
          ⚡ Actions
          <span className="nav-badge action">{actionsCount}</span>
        </button>
        
        <button 
          onClick={() => navigate('/manual-actions')}
          className={`nav-link ${isActive('/manual-actions') ? 'active' : ''}`}
        >
          🎛️ Manual Actions
        </button>

        <button 
          onClick={() => navigate('/ml-dashboard')}
          className={`nav-link ${isActive('/ml-dashboard') ? 'active' : ''}`}
        >
          🤖 ML Dashboard
        </button>
      </div>
      
      <div className="sidebar-footer">
        <RefreshTimer interval={15000} lastRefresh={lastRefresh} isRefreshing={isRefreshing} />
        {onManualRefresh && (
          <button 
            onClick={onManualRefresh}
            disabled={isRefreshing}
            className="manual-refresh-btn"
            title="Refresh data now"
          >
            🔄 Refresh Now
          </button>
        )}
        {onOpenChatbot && (
          <button 
            onClick={onOpenChatbot}
            className="chatbot-btn"
            title="Chat with AI Assistant"
          >
            🤖 AI Assistant
          </button>
        )}

        <div className="status-indicator">
          <span className="status-dot"></span>
          Live Data
        </div>
        <p>Auto-refresh: 15s</p>
      </div>
    </nav>
  );
};

export default Navigation; 