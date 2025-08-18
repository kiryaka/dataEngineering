import React, { useState } from 'react';
import Tool from './Tool';
import ComparisonPopup from './ComparisonPopup';
import { getComparisonData } from '../utils/csvLoader';
import type { ItemData, DetailedItem } from '../types/architecture';
import type { ComparisonData } from '../types/comparison';

interface RowProps {
  item: ItemData;
  category: 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting';
}

const Row: React.FC<RowProps> = ({ item, category }) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isComparisonOpen, setIsComparisonOpen] = useState(false);

  // Check if item has detailed structure
  const hasDetailedData = typeof item === 'object' && 'tools' in item;

  const handleToggle = () => {
    if (hasDetailedData) {
      setIsExpanded(!isExpanded);
    }
  };

  const handleComparisonClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    setIsComparisonOpen(true);
  };

  const handleCloseComparison = () => {
    setIsComparisonOpen(false);
  };

  // Get comparison data for the row
  const getComparisonDataForRow = () => {
    if (hasDetailedData) {
      const detailedItem = item as DetailedItem;
      return getComparisonData(detailedItem.name);
    }
    return null;
  };

  if (hasDetailedData) {
    const detailedItem = item as DetailedItem;
    const comparisonData = getComparisonDataForRow();

    return (
      <>
        <div className={`item ${category} expandable ${isExpanded ? 'expanded' : ''}`}>
          <div className="item-header" onClick={handleToggle}>
            <div className="item-title">{detailedItem.name}</div>
            <div className="item-actions">
              {isExpanded && comparisonData && (
                <button 
                  className="comparison-button"
                  onClick={handleComparisonClick}
                  title="View tool comparison"
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M3 3h18v18H3z"/>
                    <path d="M9 9h6v6H9z"/>
                    <path d="M3 9h6v6H3z"/>
                    <path d="M15 9h6v6h-6z"/>
                  </svg>
                </button>
              )}
              <div className="expand-icon">{isExpanded ? '▼' : '▶'}</div>
            </div>
          </div>

          {isExpanded && (
            <div className="tools-container">
              {detailedItem.tools.map((tool, index) => (
                <Tool key={index} tool={tool} />
              ))}
            </div>
          )}
        </div>

        <ComparisonPopup
          isOpen={isComparisonOpen}
          onClose={handleCloseComparison}
          rowName={detailedItem.name}
          comparisonData={comparisonData}
        />
      </>
    );
  }

  // Simple item (just string)
  return (
    <div className={`item ${category}`}>
      {item as string}
    </div>
  );
};

export default Row;
