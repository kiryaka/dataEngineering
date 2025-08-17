import React from 'react';
import Section from './Section';
import type { ColumnData } from '../types/architecture';

interface ColumnProps {
  column: ColumnData;
  columnType: 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting';
}

const Column: React.FC<ColumnProps> = ({ column, columnType }) => {
  return (
    <div className="column">
      <div className="column-header">
        <h3>{column.name}</h3>
      </div>
      <div className="column-content">
        {column.sections.map((section, index) => (
          <Section
            key={index}
            section={section}
            columnType={columnType}
          />
        ))}
      </div>
    </div>
  );
};

export default Column;
