import { useState, useEffect, useCallback } from 'react';

interface BMCData {
  ingest: any[];
  alerts: any[];
  actions: any[];
}

interface BMCTotals {
  ingest: number;
  alerts: number;
  actions: number;
}

interface UseBMCDataReturn {
  data: BMCData;
  totals: BMCTotals;
  loading: boolean;
  error: string | null;
  refreshData: () => void;
  lastRefresh: number;
}

const useBMCData = (maxRecords: number = 100, refreshInterval: number = 3000): UseBMCDataReturn => {
  const [data, setData] = useState<BMCData>({
    ingest: [],
    alerts: [],
    actions: []
  });
  const [totals, setTotals] = useState<BMCTotals>({
    ingest: 0,
    alerts: 0,
    actions: 0
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<number>(Date.now());

  const fetchData = useCallback(async () => {
    try {
      setError(null);
      console.log('Fetching data from API...');
      
      const ingestRes = await fetch('/api/v1/ingest/all');
      console.log('Ingest response status:', ingestRes.status);
      if (!ingestRes.ok) {
        throw new Error(`Ingest API failed: ${ingestRes.status}`);
      }
      const ingestData = await ingestRes.json();
      console.log('Ingest data received:', ingestData);
      
      const alertsRes = await fetch('/api/v1/alerts');
      console.log('Alerts response status:', alertsRes.status);
      if (!alertsRes.ok) {
        throw new Error(`Alerts API failed: ${alertsRes.status}`);
      }
      const alertsData = await alertsRes.json();
      console.log('Alerts data received:', alertsData);
      
      const actionsRes = await fetch('/api/v1/actions');
      console.log('Actions response status:', actionsRes.status);
      if (!actionsRes.ok) {
        throw new Error(`Actions API failed: ${actionsRes.status}`);
      }
      const actionsData = await actionsRes.json();
      console.log('Actions data received:', actionsData);
      console.log('Actions with source "human":', actionsData.filter((a: any) => a.source === 'human'));
      
      setData({
        ingest: ingestData,
        alerts: alertsData,
        actions: actionsData
      });
      
      setTotals({
        ingest: ingestData.length,
        alerts: alertsData.length,
        actions: actionsData.length
      });
      
      setLastRefresh(Date.now());
      setLoading(false);
    } catch (err: any) {
      console.error('Error fetching data:', err);
      setError(err.message || 'Unknown error occurred');
      setLoading(false);
    }
  }, [maxRecords]);

  const refreshData = useCallback(() => {
    console.log('refreshData called - fetching fresh data');
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, refreshInterval);
    return () => clearInterval(interval);
  }, [fetchData, refreshInterval]);

  return { data, totals, loading, error, refreshData, lastRefresh };
};

export default useBMCData; 