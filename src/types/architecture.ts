export interface ToolData {
  name: string;
  status: 'popular' | 'active' | 'emerging' | 'deprecated';
  started: number;
  peak_year: number;
  description: string;
  pros: string[];
  cons: string[];
}

export interface DetailedItem {
  name: string;
  description: string;
  category: string;
  tools: ToolData[];
}

export type ItemData = string | DetailedItem;

export interface SectionData {
  section_name: string;
  items: ItemData[];
}

export interface ColumnData {
  name: string;
  sections: SectionData[];
}

export interface ArchitectureData {
  columns: ColumnData[];
}
