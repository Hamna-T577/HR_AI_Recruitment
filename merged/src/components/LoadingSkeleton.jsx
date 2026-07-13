import React from 'react';

const LoadingSkeleton = ({ width = '100%', height = '20px', style }) => {
  return <div className="skeleton" style={{ width, height, ...style }} />;
};

export default LoadingSkeleton;