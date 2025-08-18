import React from 'react';
import type { ComparisonData } from '../types/comparison';
import './ComparisonPopup.css';

interface ComparisonPopupProps {
  isOpen: boolean;
  onClose: () => void;
  rowName: string;
  comparisonData: ComparisonData[] | null;
}

const ComparisonPopup: React.FC<ComparisonPopupProps> = ({
  isOpen,
  onClose,
  rowName,
  comparisonData
}) => {
  if (!isOpen || !comparisonData) return null;

  // Get tool names from the first row (excluding 'feature' column)
  const toolNames = comparisonData.length > 0 
    ? Object.keys(comparisonData[0]).filter(key => key !== 'feature')
    : [];

  const getRatingClass = (value: string): string => {
    if (!value || value.length < 3) return '';
    
    const rating = value.substring(0, 3);
    if (rating.startsWith('+')) {
      const num = parseInt(rating.substring(1));
      if (num >= 4) return 'rating-excellent';
      if (num >= 2) return 'rating-good';
      if (num >= 0) return 'rating-neutral';
    } else if (rating.startsWith('-')) {
      const num = parseInt(rating.substring(1));
      if (num >= 3) return 'rating-poor';
      if (num >= 1) return 'rating-bad';
    }
    return 'rating-neutral';
  };

  const stripRating = (value: string): string => {
    if (!value) return '';
    // Remove rating prefix (e.g., "+2 ", "-3 ", "+0 ") from the beginning
    if (value.startsWith('+') || value.startsWith('-')) {
      const spaceIndex = value.indexOf(' ');
      if (spaceIndex > 0 && spaceIndex <= 4) { // Rating is 2-3 chars + space
        return value.substring(spaceIndex + 1);
      }
    }
    return value;
  };

  return (
    <div className="comparison-popup-overlay" onClick={onClose}>
      <div className="comparison-popup" onClick={(e) => e.stopPropagation()}>
        <div className="comparison-popup-header">
          <h2>{rowName} - Tool Comparison</h2>
          <button className="comparison-popup-close" onClick={onClose}>
            ✕
          </button>
        </div>
        
        <div className="comparison-popup-content">
          <div className="comparison-table-container">
            <table className="comparison-table">
              <thead>
                <tr>
                  <th className="feature-column">Feature</th>
                  {toolNames.map((toolName, index) => (
                    <th key={index} className="tool-column">
                      {toolName}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {comparisonData.map((row, rowIndex) => (
                  <tr key={rowIndex}>
                    <td className="feature-cell">{row.feature}</td>
                    {toolNames.map((toolName, colIndex) => {
                      const value = row[toolName] || '';
                      return (
                        <td 
                          key={colIndex} 
                          className={`tool-cell ${getRatingClass(value)}`}
                        >
                          {stripRating(value)}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ComparisonPopup;
