import React, { useState } from 'react';
import { formatRelativeTime } from '../utils/dateUtils';
import Toast from '../components/Toaster';

interface ManualActionsPageProps {
  data: any[];
  onActionExecuted?: () => void;
}



const ManualActionsPage: React.FC<ManualActionsPageProps> = ({ data, onActionExecuted }) => {
  const [selectedAction, setSelectedAction] = useState<string>('');
  const [parameters, setParameters] = useState<Record<string, any>>({});
  const [selectedBMC, setSelectedBMC] = useState<string>('');
  const [isExecuting, setIsExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState<any>(null);
  const [executionHistory, setExecutionHistory] = useState<any[]>([]);
  const [toast, setToast] = useState<{
    message: string;
    type: 'success' | 'error' | 'info';
    isVisible: boolean;
  }>({
    message: '',
    type: 'info',
    isVisible: false
  });

  // Available actions with their parameters
  const availableActions = {
    SetFanSpeed: {
      name: 'Set Fan Speed',
      description: 'Adjust system fan speed',
      parameters: {
        fan_id: { type: 'select', options: ['Fan1', 'Fan2', 'Fan3'], label: 'Fan ID' },
        rpm: { type: 'number', min: 1000, max: 3000, label: 'RPM' }
      }
    },
    PowerCycle: {
      name: 'Power Cycle',
      description: 'Power cycle the system',
      parameters: {}
    },
    Reboot: {
      name: 'System Reboot',
      description: 'Reboot the system',
      parameters: {}
    },
    SetPowerLimit: {
      name: 'Set Power Limit',
      description: 'Set system power limit',
      parameters: {
        watts: { type: 'number', min: 100, max: 1000, label: 'Watts' }
      }
    }
  };

  // Get unique BMCs from data
  const bmcList = Array.from(new Set(data.map(item => item.bmc || item.BMC).filter(Boolean)));

  const showToast = (message: string, type: 'success' | 'error' | 'info' = 'info') => {
    setToast({
      message,
      type,
      isVisible: true
    });
  };

  const hideToast = () => {
    setToast(prev => ({ ...prev, isVisible: false }));
  };

  const handleActionChange = (action: string) => {
    setSelectedAction(action);
    setParameters({});
    setExecutionResult(null);
  };

  const handleParameterChange = (key: string, value: any) => {
    setParameters(prev => ({
      ...prev,
      [key]: value
    }));
  };

  const handleExecuteAction = async () => {
    if (!selectedAction) return;

    console.log('Executing action:', selectedAction);
    console.log('Parameters:', parameters);
    console.log('Selected BMC:', selectedBMC);

    setIsExecuting(true);
    setExecutionResult(null);

    try {
      const response = await fetch('/api/v1/actions/manual', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          bmc: selectedBMC || 'DemoBMC1',
          action: selectedAction,
          params: parameters
        }),
      });

      const result = await response.json();
      
      if (result.status === 'success') {
        setExecutionResult({
          status: 'success',
          message: result.message,
          action: selectedAction,
          parameters: parameters
        });
        showToast(`✅ ${selectedAction} executed successfully!`, 'success');
      } else {
        setExecutionResult({
          status: 'error',
          error: result.error || 'Action failed',
          details: result.message
        });
        showToast(`❌ ${selectedAction} failed: ${result.error || 'Action failed'}`, 'error');
      }
      
      // Add to execution history
      const historyEntry = {
        timestamp: new Date().toISOString(),
        action: selectedAction,
        parameters: parameters,
        result: result,
        bmc: selectedBMC || 'DemoBMC1'
      };
      setExecutionHistory(prev => [historyEntry, ...prev.slice(0, 9)]); // Keep last 10
      
      // Trigger refresh of actions data
      if (onActionExecuted) {
        console.log('Triggering refresh after manual action execution');
        onActionExecuted();
      }

    } catch (error) {
      setExecutionResult({
        error: 'Failed to execute action',
        details: error instanceof Error ? error.message : 'Unknown error'
      });
      showToast(`❌ Failed to execute ${selectedAction}: ${error instanceof Error ? error.message : 'Unknown error'}`, 'error');
    } finally {
      setIsExecuting(false);
    }
  };

  const renderParameterInput = (key: string, config: any) => {
    const value = parameters[key] || '';

    switch (config.type) {
      case 'select':
        return (
          <select
            value={value}
            onChange={(e) => handleParameterChange(key, e.target.value)}
            className="form-select"
            required
          >
            <option value="">Select {config.label}</option>
            {config.options.map((option: string) => (
              <option key={option} value={option}>{option}</option>
            ))}
          </select>
        );
      
      case 'number':
        return (
          <input
            type="number"
            value={value}
            onChange={(e) => handleParameterChange(key, parseInt(e.target.value))}
            min={config.min}
            max={config.max}
            className="form-input"
            placeholder={config.label}
            required
          />
        );
      
      case 'text':
        return (
          <input
            type="text"
            value={value}
            onChange={(e) => handleParameterChange(key, e.target.value)}
            className="form-input"
            placeholder={config.label}
            required
          />
        );
      
      default:
        return null;
    }
  };

  const canExecute = selectedAction;

  return (
    <div className="manual-actions-page">
      <Toast
        message={toast.message}
        type={toast.type}
        isVisible={toast.isVisible}
        onClose={hideToast}
      />
      <div className="page-header">
        <h1>Manual Actions</h1>
      </div>

      <div className="actions-container">
        {/* Action Selection */}
        <div className="action-selection">
          <h2>Select Action</h2>
          <div className="action-dropdown-container">
            <select
              value={selectedAction}
              onChange={(e) => handleActionChange(e.target.value)}
              className="action-dropdown"
            >
              <option value="">Choose an action...</option>
              {Object.entries(availableActions).map(([key, action]) => (
                <option key={key} value={key}>
                  {action.name} - {action.description}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Action Configuration */}
        {selectedAction && (
          <div className="action-configuration">
            <h2>Configure Action</h2>
            <div className="config-form">
              {/* BMC Selection */}
              {bmcList.length > 0 && (
                <div className="form-group">
                  <label>Target BMC</label>
                  <select
                    value={selectedBMC}
                    onChange={(e) => setSelectedBMC(e.target.value)}
                    className="form-select"
                  >
                    <option value="">All BMCs</option>
                    {bmcList.map(bmc => (
                      <option key={bmc} value={bmc}>{bmc}</option>
                    ))}
                  </select>
                </div>
              )}

              {/* Parameters */}
              {Object.entries(availableActions[selectedAction as keyof typeof availableActions].parameters).map(([key, config]) => (
                <div key={key} className="form-group">
                  <label>{config.label}</label>
                  {renderParameterInput(key, config)}
                </div>
              ))}

              {/* Execute Button */}
              <div className="form-actions">
                <button
                  onClick={handleExecuteAction}
                  disabled={!canExecute || isExecuting}
                  className={`execute-btn ${isExecuting ? 'executing' : ''}`}
                >
                  {isExecuting ? 'Executing...' : 'Execute Action'}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Execution Result */}
        {executionResult && (
          <div className="execution-result">
            <h2>Execution Result</h2>
            <div className={`result-card ${executionResult.error ? 'error' : 'success'}`}>
              {executionResult.error ? (
                <div className="error-result">
                  <h3>❌ Action Failed</h3>
                  <p>{executionResult.error}</p>
                  {executionResult.details && (
                    <details>
                      <summary>Error Details</summary>
                      <pre>{executionResult.details}</pre>
                    </details>
                  )}
                </div>
              ) : (
                <div className="success-result">
                  <h3>✅ Action Executed Successfully</h3>
                  <div className="result-details">
                    <p><strong>Action:</strong> {executionResult.action}</p>
                    <p><strong>Status:</strong> {executionResult.status}</p>
                    <p><strong>Message:</strong> {executionResult.result?.message}</p>
                    {executionResult.result?.estimated_impact && (
                      <p><strong>Impact:</strong> {executionResult.result.estimated_impact}</p>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Execution History */}
        {executionHistory.length > 0 && (
          <div className="execution-history">
            <h2>Recent Executions</h2>
            <div className="history-list">
              {executionHistory.map((entry, index) => (
                <div key={index} className="history-item">
                  <div className="history-header">
                    <span className="action-name">{entry.action}</span>
                    <span className="timestamp">{formatRelativeTime(entry.timestamp)}</span>
                  </div>
                  <div className="history-details">
                    <p><strong>BMC:</strong> {entry.bmc}</p>
                    <p><strong>Parameters:</strong> {JSON.stringify(entry.parameters)}</p>
                    <p><strong>Status:</strong> {entry.result?.status || 'Unknown'}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ManualActionsPage; 