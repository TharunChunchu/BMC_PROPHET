import React from 'react';
import DataTable from '../components/DataTable';

interface IngestPageProps {
  ingest: any[];
}

const IngestPage: React.FC<IngestPageProps> = ({ ingest }) => {
  // Map the data to ensure correct column order
  const mappedData = ingest.map(item => ({
    BMC: item.bmc || item.BMC || '-',
    Sensor: item.sensor_name || item.sensor || item.Sensor || '-',
    Value: item.value || item.Value || '-',
    Unit: item.unit || item.Unit || '-',
    Timestamp: item.timestamp || item.Timestamp || '-'
  }));

  return (
    <DataTable 
      data={mappedData} 
      dataType="Live Captured" 
      columns={['BMC', 'Sensor', 'Value', 'Unit', 'Timestamp']} 
    />
  );
};

export default IngestPage; 