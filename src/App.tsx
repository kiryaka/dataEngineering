import React, { useState, useMemo } from 'react';
import Column from './components/Column';
import { loadArchitectureData } from './utils/yamlLoader';
import './App.css';

const App: React.FC = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const allColumns = loadArchitectureData();

  const getColumnType = (columnName: string): 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting' => {
    switch (columnName.toLowerCase()) {
      case 'enablers':
        return 'enablers';
      case 'etl':
        return 'etl';
      case 'storage':
        return 'storage';
      case 'analysis':
        return 'analytics';
      case 'reporting':
        return 'reporting';
      default:
        return 'enablers';
    }
  };

  // Filter columns based on search term
  const filteredColumns = useMemo(() => {
    if (searchTerm.length < 2) return allColumns;

    return allColumns.map(column => ({
      ...column,
      sections: column.sections.map(section => ({
        ...section,
        items: section.items.filter(item => {
          // Check if item has tools (detailed structure)
          if (typeof item === 'object' && 'tools' in item) {
            // Search in tool names
            return item.tools.some(tool => 
              tool.name.toLowerCase().includes(searchTerm.toLowerCase())
            );
          }
          // For simple items, search in the item name itself
          return typeof item === 'string' && 
                 item.toLowerCase().includes(searchTerm.toLowerCase());
        })
      })).filter(section => section.items.length > 0) // Remove empty sections
    })).filter(column => column.sections.length > 0); // Remove empty columns
  }, [allColumns, searchTerm]);

  return (
    <div className="container">
      <div className="architecture-table">
        <div className="table-header">
          <h2>Modern Data Platform Architecture</h2>
          <div className="search-container">
            <div className="search-input-wrapper">
              <input
                type="text"
                placeholder="Search tools... (min 2 characters)"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="search-input"
              />
              {searchTerm.length > 0 && (
                <span
                  className="search-clear-icon"
                  onClick={() => setSearchTerm('')}
                  title="Clear search"
                >
                  ✕
                </span>
              )}
            </div>
            {searchTerm.length >= 2 && (
              <div className="search-info">
                Found {filteredColumns.reduce((total, col) => 
                  total + col.sections.reduce((secTotal, sec) => 
                    secTotal + sec.items.length, 0), 0
                )} matching items
              </div>
            )}
          </div>
        </div>

        <div className="table-content">
          {filteredColumns.map((column, index) => (
            <Column
              key={index}
              column={column}
              columnType={getColumnType(column.name)}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

export default App;
