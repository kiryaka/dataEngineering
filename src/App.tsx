import React from 'react';
import Column from './components/Column';
import { loadArchitectureData } from './utils/yamlLoader';
import './App.css';

const App: React.FC = () => {
  const columns = loadArchitectureData();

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

  return (
    <div className="container">
      <div className="architecture-table">
        <div className="table-header">
          <h2>Modern Data Platform Architecture</h2>
        </div>

        <div className="table-content">
          {columns.map((column, index) => (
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
