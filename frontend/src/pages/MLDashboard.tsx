import React, { useState, useEffect, useCallback } from 'react';
import StatCard from '../components/StatCard';
import LoadingSpinner from '../components/LoadingSpinner';

interface BMCSensor {
  bmc_name: string;
  sensors: string[];
}

interface MLPrediction {
  status: string;
  bmc_name: string;
  sensor_name: string;
  current_value: number;
  predicted_value?: number;
  trend?: string;
  confidence?: number;
  risk_score?: number;
  risk_level?: string;
  recommendation?: string;
  timestamp: number;
  threshold_analysis?: {
    current_threshold: number;
    recommended_threshold: number;
    threshold_status: string;
    threshold_recommendation: string;
  };
  historical_trends?: {
    avg_value: number;
    trend_direction: string;
    volatility: number;
    seasonal_pattern: string;
  };
  action_recommendations?: Array<{
    action: string;
    priority: string;
    description: string;
    expected_impact: string;
  }>;
}

const MLDashboard: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const [predicting, setPredicting] = useState(false);
  const [selectedBMC, setSelectedBMC] = useState<string>('');
  const [selectedSensor, setSelectedSensor] = useState<string>('');
  const [availableBMCs, setAvailableBMCs] = useState<BMCSensor[]>([]);
  const [temperaturePrediction, setTemperaturePrediction] = useState<MLPrediction | null>(null);
  const [failurePrediction, setFailurePrediction] = useState<MLPrediction | null>(null);
  const [lastUpdate, setLastUpdate] = useState<Date | null>(null);

  // Fetch available BMCs and their sensors
  const fetchAvailableBMCs = useCallback(async () => {
    try {
      const response = await fetch('/api/v1/ingest/bmcs');
      if (response.ok) {
        const data = await response.json();
        setAvailableBMCs(data);
        if (data.length > 0 && !selectedBMC) {
          setSelectedBMC(data[0].bmc_name);
          if (data[0].sensors.length > 0) {
            setSelectedSensor(data[0].sensors[0]);
          }
        }
      }
    } catch (error) {
      console.error('Error fetching BMCs:', error);
    }
  }, [selectedBMC]);

  // Fetch ML predictions on demand
  const fetchMLPredictions = useCallback(async () => {
    if (!selectedBMC || !selectedSensor) return;

    try {
      setPredicting(true);
      const sensorType = getSensorType(selectedSensor);
      
      if (sensorType === 'temperature') {
        const response = await fetch(`/api/v1/ml/predict/temperature/${selectedBMC}?sensor_name=${selectedSensor}&include_analysis=true`);
        if (response.ok) {
          const data = await response.json();
          setTemperaturePrediction(data);
        }
      } else if (sensorType === 'fan') {
        const response = await fetch(`/api/v1/ml/predict/failure/${selectedBMC}?sensor_name=${selectedSensor}&include_analysis=true`);
        if (response.ok) {
          const data = await response.json();
          setFailurePrediction(data);
        }
      }
      
      setLastUpdate(new Date());
    } catch (error) {
      console.error('Error fetching ML predictions:', error);
    } finally {
      setPredicting(false);
    }
  }, [selectedBMC, selectedSensor]);

  // Helper functions
  const getSensorType = (sensorName: string): string => {
    const lowerName = sensorName.toLowerCase();
    if (lowerName.includes('temp') || lowerName.includes('temperature')) return 'temperature';
    if (lowerName.includes('fan')) return 'fan';
    if (lowerName.includes('power')) return 'power';
    return 'other';
  };

  const getSensorInfo = (sensorName: string) => {
    const sensorType = getSensorType(sensorName);
    switch (sensorType) {
      case 'temperature':
        return { unit: '°C', icon: '🌡️', color: 'text-blue-600' };
      case 'fan':
        return { unit: 'RPM', icon: '💨', color: 'text-green-600' };
      case 'power':
        return { unit: 'W', icon: '⚡', color: 'text-yellow-600' };
      default:
        return { unit: '', icon: '📊', color: 'text-gray-600' };
    }
  };

  const getThresholdStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'critical': return 'text-red-600';
      case 'warning': return 'text-yellow-600';
      case 'normal': return 'text-green-600';
      default: return 'text-gray-600';
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority.toLowerCase()) {
      case 'high': return 'bg-red-100 text-red-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'increasing': return '↗️';
      case 'decreasing': return '↘️';
      case 'stable': return '→';
      default: return '→';
    }
  };

  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'high': return 'text-red-600';
      case 'medium': return 'text-yellow-600';
      case 'low': return 'text-green-600';
      default: return 'text-gray-600';
    }
  };

  // Load BMCs on component mount
  useEffect(() => {
    fetchAvailableBMCs();
  }, [fetchAvailableBMCs]);

  // Reset predictions when BMC or sensor changes
  useEffect(() => {
    setTemperaturePrediction(null);
    setFailurePrediction(null);
    setLastUpdate(null);
  }, [selectedBMC, selectedSensor]);

  const sensorType = getSensorType(selectedSensor);
  const sensorInfo = getSensorInfo(selectedSensor);

  return (
    <div className="ml-dashboard">
      <div className="dashboard-header">
        <h1>🤖 ML-Powered BMC Management</h1>
        {lastUpdate && (
          <div className="last-update">
            Last updated: {lastUpdate.toLocaleTimeString()}
          </div>
        )}
      </div>

      {/* BMC and Sensor Selection */}
      <div className="selection-controls">
        <div className="control-group">
          <label>Select BMC:</label>
          <select 
            className="bmc-select"
            value={selectedBMC}
            onChange={(e) => setSelectedBMC(e.target.value)}
          >
            <option value="">Choose BMC...</option>
            {availableBMCs.map((bmc) => (
              <option key={bmc.bmc_name} value={bmc.bmc_name}>
                {bmc.bmc_name}
              </option>
            ))}
          </select>
        </div>

        <div className="control-group">
          <label>Select Sensor:</label>
          <select 
            className="sensor-select"
            value={selectedSensor}
            onChange={(e) => setSelectedSensor(e.target.value)}
            disabled={!selectedBMC}
          >
            <option value="">Choose Sensor...</option>
            {selectedBMC && availableBMCs
              .find(bmc => bmc.bmc_name === selectedBMC)
              ?.sensors.map((sensor) => (
                <option key={sensor} value={sensor}>
                  {sensor}
                </option>
              ))}
          </select>
        </div>

        <button 
          className="predict-btn"
          onClick={fetchMLPredictions}
          disabled={!selectedBMC || !selectedSensor || predicting}
        >
          {predicting ? 'Predicting...' : '🔮 Run Prediction'}
        </button>
      </div>

      {/* Dynamic Stat Cards based on sensor type */}
      <div className="stats-grid">
        {sensorType === 'temperature' && temperaturePrediction && (
          <>
            <StatCard 
              icon="🌡️"
              title="Current Temperature"
              value={`${temperaturePrediction.current_value}${sensorInfo.unit}`}
              label={`${selectedSensor} | ${selectedBMC}`}
            />
            
            <StatCard 
              icon="🔮"
              title="Predicted Temperature"
              value={`${temperaturePrediction.predicted_value?.toFixed(1)}${sensorInfo.unit}`}
              label={`${temperaturePrediction.trend || 'N/A'} ${getTrendIcon(temperaturePrediction.trend || '')} | Confidence: ${((temperaturePrediction.confidence || 0) * 100).toFixed(1)}%`}
            />

            <StatCard 
              icon="⚡"
              title="Thermal Efficiency"
              value={`${temperaturePrediction.threshold_analysis?.threshold_status || 'N/A'}`}
              label={`Threshold: ${temperaturePrediction.threshold_analysis?.current_threshold || 'N/A'}${sensorInfo.unit}`}
            />
          </>
        )}

        {sensorType === 'fan' && failurePrediction && (
          <>
            <StatCard 
              icon="💨"
              title="Current Fan Speed"
              value={`${failurePrediction.current_value}${sensorInfo.unit}`}
              label={`${selectedSensor} | ${selectedBMC}`}
            />
            
            <StatCard 
              icon="⚠️"
              title="Failure Risk"
              value={failurePrediction.risk_level?.toUpperCase() || 'N/A'}
              label={`Score: ${((failurePrediction.risk_score || 0) * 100).toFixed(1)}% | ${failurePrediction.recommendation || 'No risk detected'}`}
            />

            <StatCard 
              icon="🔧"
              title="Maintenance Status"
              value={failurePrediction.risk_score && failurePrediction.risk_score > 0.6 ? 'Required' : 'Good'}
              label={`Risk Level: ${failurePrediction.risk_level || 'N/A'}`}
            />
          </>
        )}

        {sensorType === 'power' && (
          <>
            <StatCard 
              icon="⚡"
              title="Power Consumption"
              value="N/A"
              label={`${selectedSensor} | ${selectedBMC}`}
            />
            
            <StatCard 
              icon="📊"
              title="Efficiency"
              value="N/A"
              label="Analysis not available for power sensors"
            />
          </>
        )}
      </div>

      {/* Dynamic ML Sections based on predictions */}
      <div className="ml-sections">
        {sensorType === 'temperature' && temperaturePrediction && (
          <div className="ml-section">
            <h2>🌡️ Temperature Prediction & Analysis</h2>
            <div className="prediction-card">
              <div className="prediction-header">
                <span className="sensor-name">{temperaturePrediction.sensor_name}</span>
                <span className="confidence">Confidence: {((temperaturePrediction.confidence || 0) * 100).toFixed(1)}%</span>
              </div>
              
              <div className="prediction-values">
                <div className="current-value">
                  <label>Current:</label>
                  <span className="value">{temperaturePrediction.current_value}{sensorInfo.unit}</span>
                </div>
                <div className="predicted-value">
                  <label>Predicted:</label>
                  <span className="value">{temperaturePrediction.predicted_value?.toFixed(1)}{sensorInfo.unit}</span>
                  <span className="trend">{getTrendIcon(temperaturePrediction.trend || '')} {temperaturePrediction.trend}</span>
                </div>
              </div>

              {/* Threshold Analysis */}
              {temperaturePrediction.threshold_analysis && (
                <div className="threshold-analysis">
                  <h4>Threshold Analysis</h4>
                  <div className="threshold-details">
                    <div className="threshold-item">
                      <label>Current Threshold:</label>
                      <span>{temperaturePrediction.threshold_analysis.current_threshold}{sensorInfo.unit}</span>
                    </div>
                    <div className="threshold-item">
                      <label>Recommended Threshold:</label>
                      <span>{temperaturePrediction.threshold_analysis.recommended_threshold}{sensorInfo.unit}</span>
                    </div>
                    <div className="threshold-status">
                      <label>Status:</label>
                      <span className={getThresholdStatusColor(temperaturePrediction.threshold_analysis.threshold_status)}>
                        {temperaturePrediction.threshold_analysis.threshold_status}
                      </span>
                    </div>
                  </div>
                  <div className="threshold-recommendation">
                    {temperaturePrediction.threshold_analysis.threshold_recommendation}
                  </div>
                </div>
              )}

              {/* Historical Trends */}
              {temperaturePrediction.historical_trends && (
                <div className="historical-trends">
                  <h4>Historical Trends</h4>
                  <div className="trend-details">
                    <div className="trend-item">
                      <label>Average Value:</label>
                      <span>{temperaturePrediction.historical_trends.avg_value.toFixed(1)}{sensorInfo.unit}</span>
                    </div>
                    <div className="trend-item">
                      <label>Trend Direction:</label>
                      <span>{temperaturePrediction.historical_trends.trend_direction}</span>
                    </div>
                    <div className="trend-item">
                      <label>Volatility:</label>
                      <span>{temperaturePrediction.historical_trends.volatility.toFixed(2)}</span>
                    </div>
                  </div>
                </div>
              )}

              {/* Action Recommendations */}
              {temperaturePrediction.action_recommendations && (
                <div className="action-recommendations">
                  <h4>Action Recommendations</h4>
                  <div className="recommendations-list">
                    {temperaturePrediction.action_recommendations.map((rec, index) => (
                      <div key={index} className="recommendation-item">
                        <div className="recommendation-header">
                          <span className={`priority-badge ${getPriorityColor(rec.priority)}`}>
                            {rec.priority}
                          </span>
                          <span className="action-name">{rec.action}</span>
                        </div>
                        <div className="recommendation-description">{rec.description}</div>
                        <div className="recommendation-impact">
                          <strong>Expected Impact:</strong> {rec.expected_impact}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="timestamp">
                Updated: {new Date(temperaturePrediction.timestamp * 1000).toLocaleString()}
              </div>
            </div>
          </div>
        )}

        {sensorType === 'fan' && failurePrediction && (
          <div className="ml-section">
            <h2>⚠️ Failure Risk Assessment</h2>
            <div className="prediction-card">
              <div className="prediction-header">
                <span className="sensor-name">{failurePrediction.sensor_name}</span>
                <span className={`risk-level ${getRiskColor(failurePrediction.risk_level || '')}`}>
                  {failurePrediction.risk_level?.toUpperCase()}
                </span>
              </div>
              
              <div className="prediction-values">
                <div className="current-value">
                  <label>Current Speed:</label>
                  <span className="value">{failurePrediction.current_value}{sensorInfo.unit}</span>
                </div>
                <div className="risk-score">
                  <label>Risk Score:</label>
                  <span className={`value ${getRiskColor(failurePrediction.risk_level || '')}`}>
                    {((failurePrediction.risk_score || 0) * 100).toFixed(1)}%
                  </span>
                </div>
              </div>

              <div className="recommendation">
                <strong>Recommendation:</strong> {failurePrediction.recommendation}
              </div>

              {/* Action Recommendations */}
              {failurePrediction.action_recommendations && (
                <div className="action-recommendations">
                  <h4>Maintenance Actions</h4>
                  <div className="recommendations-list">
                    {failurePrediction.action_recommendations.map((rec, index) => (
                      <div key={index} className="recommendation-item">
                        <div className="recommendation-header">
                          <span className={`priority-badge ${getPriorityColor(rec.priority)}`}>
                            {rec.priority}
                          </span>
                          <span className="action-name">{rec.action}</span>
                        </div>
                        <div className="recommendation-description">{rec.description}</div>
                        <div className="recommendation-impact">
                          <strong>Expected Impact:</strong> {rec.expected_impact}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="timestamp">
                Updated: {new Date(failurePrediction.timestamp * 1000).toLocaleString()}
              </div>
            </div>
          </div>
        )}

        {/* No predictions yet */}
        {!temperaturePrediction && !failurePrediction && selectedBMC && selectedSensor && (
          <div className="ml-section">
            <h2>🔮 Ready for Prediction</h2>
            <div className="prediction-card">
              <p>Click "Run Prediction" to analyze {selectedSensor} on {selectedBMC}</p>
              <p>This will provide:</p>
              <ul>
                <li>Current and predicted values</li>
                <li>Threshold analysis and recommendations</li>
                <li>Historical trends and patterns</li>
                <li>Action recommendations based on ML insights</li>
              </ul>
            </div>
          </div>
        )}

        {/* No BMC/Sensor selected */}
        {(!selectedBMC || !selectedSensor) && (
          <div className="ml-section">
            <h2>🔮 Select BMC and Sensor</h2>
            <div className="prediction-card">
              <p>Please select a BMC and sensor to start ML analysis</p>
            </div>
          </div>
        )}
      </div>

      {/* Loading indicator */}
      {predicting && (
        <div className="loading-overlay">
          <LoadingSpinner size="lg" color="primary" />
          <p>Running ML prediction for {selectedSensor} on {selectedBMC}...</p>
        </div>
      )}
    </div>
  );
};

export default MLDashboard; 