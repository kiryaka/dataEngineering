import React from 'react';
import Row from './Row';
import type { SectionData } from '../types/architecture';

interface SectionProps {
  section: SectionData;
  columnType: 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting';
}

const Section: React.FC<SectionProps> = ({ section, columnType }) => {
  const getCategory = (columnType: string): 'enablers' | 'etl' | 'storage' | 'analytics' | 'reporting' => {
    switch (columnType.toLowerCase()) {
      case 'enablers':
        return 'enablers';
      case 'etl':
        return 'etl';
      case 'storage':
        return 'storage';
      case 'analytics':
        return 'analytics';
      case 'reporting':
        return 'reporting';
      default:
        return 'enablers';
    }
  };

  return (
    <div className="section">
      <div className="section-header">
        {section.section_name}
      </div>
      {section.items.map((item, index) => (
        <Row
          key={index}
          item={item}
          category={getCategory(columnType)}
        />
      ))}
    </div>
  );
};

export default Section;
