import React from 'react';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  color?: 'primary' | 'white';
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ 
  size = 'md', 
  color = 'primary' 
}) => {
  const sizeStyles = {
    sm: { width: '16px', height: '16px' },
    md: { width: '32px', height: '32px' },
    lg: { width: '48px', height: '48px' }
  };

  const colorStyles = {
    primary: 'var(--primary-600)',
    white: 'white'
  };

  return (
    <div 
      className="loading-spinner"
      style={{
        ...sizeStyles[size],
        borderColor: colorStyles[color]
      }}
    >
    </div>
  );
};

export default LoadingSpinner; 