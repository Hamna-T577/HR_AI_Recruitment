import React from 'react';

const StatCard = ({ label, value, emoji }) => {
  return (
    <div className="card stat-card">
      <div style={{ fontSize: '2rem' }}>{emoji}</div>
      <div className="stat-value">{value}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
};

export default StatCard;