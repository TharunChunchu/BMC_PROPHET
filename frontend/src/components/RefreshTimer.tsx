import React, { useState, useEffect } from 'react';

interface RefreshTimerProps {
  interval: number; // in milliseconds
  lastRefresh: number;
  isRefreshing?: boolean;
}

const RefreshTimer: React.FC<RefreshTimerProps> = ({ interval, lastRefresh, isRefreshing = false }) => {
  const [timeLeft, setTimeLeft] = useState(Math.floor(interval / 1000));

  useEffect(() => {
    const calculateTimeLeft = () => {
      const now = Date.now();
      const timeSinceLastRefresh = Math.floor((now - lastRefresh) / 1000);
      const totalIntervalSeconds = Math.floor(interval / 1000);
      const remaining = Math.max(0, totalIntervalSeconds - timeSinceLastRefresh);
      return remaining;
    };

    // Set initial time left
    setTimeLeft(calculateTimeLeft());

    const timer = setInterval(() => {
      const remaining = calculateTimeLeft();
      setTimeLeft(remaining);
    }, 1000);

    return () => clearInterval(timer);
  }, [interval, lastRefresh]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const isAboutToRefresh = timeLeft <= 3 && timeLeft > 0;
  
  return (
    <div className={`refresh-timer ${isRefreshing ? 'refreshing' : ''} ${isAboutToRefresh ? 'about-to-refresh' : ''}`}>
      <span className="refresh-icon">🔄</span>
      <span className="refresh-text">
        {isRefreshing ? 'Refreshing...' : `Next refresh in ${formatTime(timeLeft)}`}
      </span>
    </div>
  );
};

export default RefreshTimer; 