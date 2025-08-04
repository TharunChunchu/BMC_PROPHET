import React from 'react';

interface StatCardProps {
  icon: string;
  title: string;
  value: number | string;
  label: string;
}

const StatCard: React.FC<StatCardProps> = ({ icon, title, value, label }) => {
  return (
    <div className="stat-card">
      <div className="stat-icon">{icon}</div>
      <div className="stat-content">
        <h3>{title}</h3>
        <div className="stat-number">{value}</div>
        <div className="stat-label">{label}</div>
      </div>
    </div>
  );
};

export default StatCard; 