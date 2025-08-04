import React from 'react';
import DataTable from '../components/DataTable';
import { formatRelativeTime } from '../utils/dateUtils';

interface ActionsPageProps {
  actions: any[];
}

const ActionsPage: React.FC<ActionsPageProps> = ({ actions }) => {
  // Map the data to ensure correct column order and handle nested action structure
  const mappedData = actions.map(item => {
    // Handle nested action structure from the backend
    const actionData = item.action || {};
    const actionName = actionData.name || 'Unknown Action';
    const actionType = actionData.action || 'Unknown Type';
    
    // Format the result message for better display
    const resultData = item.result || {};
    const resultMessage = resultData.response?.Message || 'No result message';
    
    return {
      BMC: item.bmc || '-',
      Action: (
        <div className="action-cell">
          <div className="action-name">{actionName}</div>
          <div className="action-type">{actionType}</div>
        </div>
      ),
      Source: item.source ? (
        <span className={`source-badge ${item.source}`}>
          {item.source === 'ai' ? '🤖 AI' : 
           (item.source === 'manual' || item.source === 'human') ? '👤 Manual' : 
           item.source === 'automated' ? '⚡ Automated' : '❓ Unknown'}
        </span>
      ) : '❓ Unknown',
      Status: (
        <div className="status-cell">
          <span className={`status-indicator ${resultData.status || 'unknown'}`}>{
            resultData.status === 'success' ? '✅' : 
            resultData.status === 'error' ? '❌' : 
            resultData.status === 'pending' ? '⏳' : '❓'
          }</span>
          <span className="status-text">{resultData.status || 'Unknown'}</span>
        </div>
      ),
      Result: (
        <div className="result-cell">
          <div className="result-message">{resultMessage}</div>
          {actionData.triggered_by && (
            <div className="result-triggered-by">
              <strong>Triggered by:</strong> {actionData.triggered_by.sensor_name} = {actionData.triggered_by.value}{actionData.triggered_by.unit}
            </div>
          )}
          {actionData.params && (
            <div className="result-params">
              <strong>Params:</strong> {Object.entries(actionData.params).map(([key, value]) => `${key}: ${value}`).join(', ')}
            </div>
          )}
        </div>
      ),
      Timestamp: (() => {
        const ts = item.timestamp;
        if (typeof ts !== 'number' || isNaN(ts)) return '-';
        return formatRelativeTime(ts);
      })()
    };
  });

  // Calculate statistics
  const totalActions = actions.length;
  const aiActions = actions.filter(a => a.source === 'ai').length;
  const manualActions = actions.filter(a => a.source === 'manual' || a.source === 'human').length;
  const automatedActions = actions.filter(a => a.source === 'automated').length;
  const successRate = actions.filter(a => a.result?.status === 'success').length / totalActions * 100;

  return (
    <div className="actions-page">

      {/* Statistics Cards */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">📊</div>
          <div className="stat-content">
            <div className="stat-value">{totalActions}</div>
            <div className="stat-label">Total Actions</div>
          </div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon">🤖</div>
          <div className="stat-content">
            <div className="stat-value">{aiActions}</div>
            <div className="stat-label">AI Actions</div>
          </div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon">👤</div>
          <div className="stat-content">
            <div className="stat-value">{manualActions}</div>
            <div className="stat-label">Manual Actions</div>
          </div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon">⚡</div>
          <div className="stat-content">
            <div className="stat-value">{automatedActions}</div>
            <div className="stat-label">Automated Actions</div>
          </div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon">✅</div>
          <div className="stat-content">
            <div className="stat-value">{successRate.toFixed(1)}%</div>
            <div className="stat-label">Success Rate</div>
          </div>
        </div>
      </div>

      {/* Actions Table */}
      <div className="table-container">
        <DataTable 
          data={mappedData} 
          dataType="actions" 
          columns={['BMC', 'Action', 'Source', 'Status', 'Result', 'Timestamp']} 
          recordsPerPage={5}
        />
      </div>
    </div>
  );
};

export default ActionsPage; 