import React, { useState } from 'react';

interface ToolData {
  name: string;
  status: 'popular' | 'active' | 'emerging' | 'deprecated';
  started: number;
  peak_year: number;
  description: string;
  pros: string[];
  cons: string[];
}

interface ToolProps {
  tool: ToolData;
}

const Tool: React.FC<ToolProps> = ({ tool }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'popular':
        return '🔥';
      case 'active':
        return '✅';
      case 'emerging':
        return '🚀';
      case 'deprecated':
        return '⚠️';
      default:
        return '•';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'popular':
        return 'text-green-600';
      case 'active':
        return 'text-blue-600';
      case 'emerging':
        return 'text-purple-600';
      case 'deprecated':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  const toggleExpanded = () => {
    setIsExpanded(!isExpanded);
  };

  return (
    <div className="tool-item" onClick={toggleExpanded}>
      <div className="tool-content">
        <div className="tool-status-icon">
          <span className={getStatusColor(tool.status)} title={`${tool.status}: ${tool.description}`}>
            {getStatusIcon(tool.status)}
          </span>
        </div>
        
        <div className="tool-name">{tool.name}</div>
        
        <div className="tool-years">
          {tool.started} → {tool.peak_year}
        </div>
        
        <div className="tool-expand-icon">
          {isExpanded ? '▼' : '▶'}
        </div>
      </div>
      
      {isExpanded && (
        <div className="tool-details">
          <div className="detail-section">
            <h4>Description</h4>
            <p>{tool.description}</p>
          </div>
          
          <div className="detail-section">
            <h4>Pros</h4>
            <ul>
              {tool.pros.map((pro, index) => (
                <li key={index}>✅ {pro}</li>
              ))}
            </ul>
          </div>
          
          <div className="detail-section">
            <h4>Cons</h4>
            <ul>
              {tool.cons.map((con, index) => (
                <li key={index}>❌ {con}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};

export default Tool;
