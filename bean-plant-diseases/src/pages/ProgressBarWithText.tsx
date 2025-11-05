import React from 'react';
import './PredictionPage.css';

interface ProgressBarWithTextProps {
  progress: number;
}

const ProgressBarWithText: React.FC<ProgressBarWithTextProps> = ({ progress }) => {
  // Ensure progress is between 0 and 1
  const normalizedProgress = Math.min(Math.max(progress, 0), 1);
  const progressPercent = Math.round(normalizedProgress * 100);
  
  return (
    <div className="custom-progress">
      <div 
        className="progress-bar" 
        style={{ width: `${progressPercent}%` }}
      ></div>
      <div className="progress-text">{progressPercent}%</div>
    </div>
  );
};

export default ProgressBarWithText;