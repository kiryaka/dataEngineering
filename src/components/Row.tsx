import React, { useState } from 'react';
import Tool from './Tool';
import type { ItemData, DetailedItem } from '../types/architecture';

interface RowProps {
  item: ItemData;
  category: 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting';
}

const Row: React.FC<RowProps> = ({ item, category }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  // Check if item has detailed structure
  const hasDetailedData = typeof item === 'object' && 'tools' in item;

  const handleToggle = () => {
    if (hasDetailedData) {
      setIsExpanded(!isExpanded);
    }
  };

  if (hasDetailedData) {
    const detailedItem = item as DetailedItem;

    return (
      <div className={`item ${category} expandable ${isExpanded ? 'expanded' : ''}`}>
        <div className="item-header" onClick={handleToggle}>
          <div className="item-title">{detailedItem.name}</div>
          <div className="expand-icon">{isExpanded ? '▼' : '▶'}</div>
        </div>

        {isExpanded && (
          <div className="tools-container">
            {detailedItem.tools.map((tool, index) => (
              <Tool key={index} tool={tool} />
            ))}
          </div>
        )}
      </div>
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
