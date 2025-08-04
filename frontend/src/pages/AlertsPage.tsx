import React from 'react';
import DataTable from '../components/DataTable';

interface AlertsPageProps {
  alerts: any[];
}

const AlertsPage: React.FC<AlertsPageProps> = ({ alerts }) => {
  // Map the data to ensure correct column order
  const mappedData = alerts.map(item => ({
    BMC: item.bmc || item.BMC || '-',
    Sensor: item.sensor || item.Sensor || '-',
    Level: item.level || item.Level || '-',
    Value: item.value || item.Value || '-',
    Threshold: item.threshold || item.Threshold || '-',
    Timestamp: item.timestamp || item.Timestamp || '-'
  }));

  return (
    <DataTable 
      data={mappedData} 
      dataType="alerts" 
      columns={['BMC', 'Sensor', 'Level', 'Value', 'Threshold', 'Timestamp']} 
    />
  );
};

export default AlertsPage; 