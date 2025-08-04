import React, { useState } from 'react';
import Pagination from './Pagination';
import Tooltip from './Tooltip';
import { formatTimestamp } from '../utils/dateUtils';

interface DataTableProps {
  data: any[];
  dataType: string;
  columns: string[];
  recordsPerPage?: number;
  maxRecords?: number;
}

const DataTable: React.FC<DataTableProps> = ({ 
  data, 
  dataType, 
  columns, 
  recordsPerPage = 10, 
  maxRecords = 100 
}) => {
  const [currentPage, setCurrentPage] = useState(1);

  const getCurrentRecords = () => {
    const indexOfLastRecord = currentPage * recordsPerPage;
    const indexOfFirstRecord = indexOfLastRecord - recordsPerPage;
    return data.slice(indexOfFirstRecord, indexOfLastRecord);
  };

  const formatValue = (value: any, column: string) => {
    // Handle React elements (JSX) - don't try to stringify them
    if (React.isValidElement(value)) {
      return value;
    }
    
    // Handle objects that are not React elements
    if (typeof value === 'object' && value !== null) {
      try {
        return JSON.stringify(value);
      } catch (error) {
        // If JSON.stringify fails (circular reference), return a fallback
        return '[Complex Object]';
      }
    }
    
    // Handle timestamp formatting
    if (column.toLowerCase().includes('timestamp') || column.toLowerCase().includes('time')) {
      return formatTimestamp(value);
    }
    
    return value || '-';
  };

  const getValueColor = (value: any, column: string) => {
    if (column.toLowerCase().includes('level')) {
      if (value === 'critical') return 'text-red-600 font-semibold';
      if (value === 'warning') return 'text-yellow-600 font-semibold';
      if (value === 'info') return 'text-blue-600 font-semibold';
    }
    if (column.toLowerCase().includes('result')) {
      if (value === 'success') return 'text-green-600 font-semibold';
      if (value === 'failed') return 'text-red-600 font-semibold';
    }
    return '';
  };

  const currentData = getCurrentRecords();

  return (
    <div className="data-page">
      <h1>{dataType.charAt(0).toUpperCase() + dataType.slice(1)} Data</h1>
      
      {data.length === 0 ? (
        <div className="empty-state">
          <p>No {dataType} data available</p>
        </div>
      ) : (
        <>
          <div className="data-table-container">
            <table className="data-table">
              <thead>
                <tr>
                  {columns.map((col, i) => (
                    <th key={i}>{col}</th>
                  ))}
                </tr>
              </thead>
                                          <tbody>
                              {currentData.map((row: any, i) => (
                                <tr key={i}>
                                  {Object.values(row).map((value: any, j) => {
                                    const column = columns[j];
                                    const formattedValue = formatValue(value, column);
                                    const valueColor = getValueColor(value, column);
                                    
                                    // Handle React elements (JSX)
                                    if (React.isValidElement(formattedValue)) {
                                      return (
                                        <td key={j}>
                                          {formattedValue}
                                        </td>
                                      );
                                    }
                                    
                                    // Handle string values
                                    const stringValue = String(formattedValue);
                                    const isLongValue = stringValue.length > 50;
                                    
                                    return (
                                      <td key={j}>
                                        {isLongValue ? (
                                          <Tooltip content={stringValue}>
                                            <span className={`truncate block max-w-xs ${valueColor}`}>
                                              {stringValue.substring(0, 50)}...
                                            </span>
                                          </Tooltip>
                                        ) : (
                                          <span className={valueColor}>
                                            {stringValue}
                                          </span>
                                        )}
                                      </td>
                                    );
                                  })}
                                </tr>
                              ))}
                            </tbody>
            </table>
          </div>
          <Pagination 
            data={data} 
            dataType={dataType} 
            currentPage={currentPage}
            recordsPerPage={recordsPerPage}
            maxRecords={maxRecords}
            onPageChange={setCurrentPage}
          />
        </>
      )}
    </div>
  );
};

export default DataTable; 