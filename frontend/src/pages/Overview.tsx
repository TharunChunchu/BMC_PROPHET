import React, { useEffect, useState } from 'react';
import StatCard from '../components/StatCard';
import { formatRelativeTime } from '../utils/dateUtils';

interface OverviewProps {
  ingest: any[];
  alerts: any[];
  actions: any[];
  totals: {
    ingest: number;
    alerts: number;
    actions: number;
  };
}

const Overview: React.FC<OverviewProps> = ({ ingest, alerts, actions, totals }) => {
  const [animateStats, setAnimateStats] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setAnimateStats(true), 100);
    return () => clearTimeout(timer);
  }, []);

  const formatTimestamp = (timestamp: number | undefined) => {
    return formatRelativeTime(timestamp);
  };

  // Filter out alerts with empty or invalid data
  const validAlerts = alerts.filter(alert => 
    alert.bmc && 
    alert.sensor && 
    alert.level && 
    alert.message && 
    alert.bmc.trim() !== '' && 
    alert.sensor.trim() !== '' && 
    alert.level.trim() !== '' && 
    alert.message.trim() !== ''
  );

  // Filter out ingest data with empty or invalid data
  const validIngest = ingest.filter(item => 
    item.bmc && 
    item.sensor_name && 
    item.value !== undefined && 
    item.bmc.trim() !== '' && 
    item.sensor_name.trim() !== ''
  );

  // Filter out actions with empty or invalid data
  const validActions = actions.filter(action => 
    action.bmc && 
    action.action?.name && 
    action.bmc.trim() !== '' && 
    action.action.name.trim() !== ''
  );

  return (
    <div className="overview-page">
      <h1>Dashboard Overview</h1>
      
      <div className={`stats-grid ${animateStats ? 'animate-stats' : ''}`}>
        <StatCard 
          icon="📥"
          title="Data Ingestion"
          value={totals.ingest}
          label="Total Records"
        />
        
        <StatCard 
          icon="⚠️"
          title="Active Alerts"
          value={totals.alerts}
          label="Total Alerts"
        />
        
        <StatCard 
          icon="⚡"
          title="Actions Taken"
          value={totals.actions}
          label="Total Actions"
        />
        
        <StatCard 
          icon="🖥️"
          title="BMC Systems"
          value="2"
          label="Connected"
        />
      </div>
      
      <div className="recent-data-section">
        <h2>Recent Activity</h2>
        
        <div className="recent-grid">
          <div className="recent-card">
            <h3>Latest Sensor Data</h3>
            <div className="recent-list">
              {validIngest.slice(0, 5).map((item: any, i) => (
                <div key={i} className="recent-item">
                  <div className="recent-item-main">
                    <strong>{item.bmc}</strong> - {item.sensor_name}
                  </div>
                  <div className="recent-item-value">
                    {item.value || 0} {item.unit || ''}
                  </div>
                  <div className="recent-item-time">
                    {formatTimestamp(item.timestamp)}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          <div className="recent-card">
            <h3>Recent Alerts</h3>
            <div className="recent-list">
              {validAlerts.slice(0, 5).map((alert: any, i) => (
                <div key={i} className={`recent-item alert-${alert.level}`}>
                  <div className="recent-item-main">
                    <strong>{alert.bmc}</strong> - {alert.sensor}
                  </div>
                  <div className="recent-item-value">
                    {alert.level.toUpperCase()}
                  </div>
                  <div className="recent-item-time">
                    {formatTimestamp(alert.timestamp)}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          <div className="recent-card">
            <h3>Recent Actions</h3>
            <div className="recent-list">
              {validActions.slice(0, 5).map((action: any, i) => (
                <div key={i} className="recent-item">
                  <div className="recent-item-main">
                    <strong>{action.bmc}</strong> - {action.action.name}
                  </div>
                  <div className="recent-item-value">
                    {action.result?.status || 'Unknown Status'}
                  </div>
                  <div className="recent-item-time">
                    {formatTimestamp(action.timestamp)}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Overview; 