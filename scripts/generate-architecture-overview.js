#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import yaml from 'js-yaml';

// Get __dirname equivalent in ES modules
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Function to read and parse YAML file
function readYamlFile(filePath) {
  try {
    const fileContent = fs.readFileSync(filePath, 'utf8');
    return yaml.load(fileContent);
  } catch (error) {
    console.error(`Error reading ${filePath}:`, error.message);
    return null;
  }
}

// Function to process a single YAML file and extract its content
function processYamlFile(filePath, columnName) {
  const data = readYamlFile(filePath);
  if (!data) return null;

  const sectionName = path.basename(filePath, '.yaml');
  const items = data.items || [];
  
  // Process items to extract tool information
  const processedItems = items.map(item => {
    if (typeof item === 'string') {
      return { name: item, type: 'simple' };
    } else if (item.tools && Array.isArray(item.tools)) {
      return {
        name: item.name,
        type: 'detailed',
        tools: item.tools.map(tool => ({
          name: tool.name,
          status: tool.status,
          started: tool.started,
          peak_year: tool.peak_year,
          description: tool.description,
          pros: tool.pros || [],
          cons: tool.cons || []
        }))
      };
    }
    return { name: item.name || 'Unknown', type: 'unknown' };
  });

  return {
    section_name: sectionName,
    items: processedItems
  };
}

// Function to generate the overview content
function generateOverview(columnsData) {
  let overview = `# Modern Data Platform Architecture - Complete Overview\n\n`;
  
  // Add generation timestamp
  overview += `*Generated on: ${new Date().toISOString()}*\n\n`;
  
  // Process each column
  columnsData.forEach(column => {
    overview += `## ${column.name.toUpperCase()} COLUMN\n\n`;
    
    column.sections.forEach(section => {
      overview += `### ${section.section_name.toUpperCase()}\n`;
      
      section.items.forEach(item => {
        if (item.type === 'simple') {
          overview += `- **${item.name}**\n`;
        } else if (item.type === 'detailed') {
          overview += `- **${item.name}**\n`;
          if (item.tools && item.tools.length > 0) {
            item.tools.forEach(tool => {
              const statusIcon = getStatusIcon(tool.status);
              overview += `  - ${statusIcon} **${tool.name}** (${tool.started} → ${tool.peak_year})\n`;
              overview += `    - Description: ${tool.description}\n`;
              if (tool.pros.length > 0) {
                overview += `    - Pros: ${tool.pros.join(', ')}\n`;
              }
              if (tool.cons.length > 0) {
                overview += `    - Cons: ${tool.cons.join(', ')}\n`;
              }
            });
          }
        }
      });
      
      overview += '\n';
    });
    
    overview += '\n';
  });
  
  // Add technical features section
  overview += `## KEY TECHNICAL FEATURES\n\n`;
  overview += `### EXPANDABLE ROWS\n`;
  overview += `- Each major item can expand to show detailed tools\n`;
  overview += `- Tools include: status (🔥✅🚀⚠️), years (start→peak), description, pros/cons\n`;
  overview += `- Click to expand/collapse tool details\n\n`;
  
  overview += `### SCROLLING SYSTEM\n`;
  overview += `- Column-based scrolling with \`scrollbar-gutter: stable\`\n`;
  overview += `- No layout jumping when scrollbars appear\n`;
  overview += `- Content properly centered within columns\n\n`;
  
  overview += `### RESPONSIVE DESIGN\n`;
  overview += `- 5-column grid layout (Enablers, ETL, Storage, Analysis, Reporting)\n`;
  overview += `- Sticky headers for navigation\n`;
  overview += `- Mobile-responsive with stacked columns\n\n`;
  
  overview += `### STYLING\n`;
  overview += `- Color-coded columns with gradient backgrounds\n`;
  overview += `- Hover effects and smooth transitions\n`;
  overview += `- Professional typography and spacing\n`;
  
  return overview;
}

// Function to get status icon
function getStatusIcon(status) {
  const icons = {
    'popular': '🔥',
    'active': '✅',
    'emerging': '🚀',
    'deprecated': '⚠️'
  };
  return icons[status] || '•';
}

// Main function to process all columns
function main() {
  const columnsDir = path.join(__dirname, '..', 'src', 'data', 'columns');
  const outputFile = path.join(__dirname, '..', 'ai-context', 'architecture-overview.md');
  
  console.log('🔍 Scanning columns directory...');
  
  // Check if columns directory exists
  if (!fs.existsSync(columnsDir)) {
    console.error('❌ Columns directory not found:', columnsDir);
    process.exit(1);
  }
  
  const columns = [];
  
  // Read column directories
  const columnDirs = fs.readdirSync(columnsDir, { withFileTypes: true })
    .filter(dirent => dirent.isDirectory())
    .map(dirent => dirent.name);
  
  console.log(`📁 Found columns: ${columnDirs.join(', ')}`);
  
  // Process each column
  columnDirs.forEach(columnName => {
    const columnDir = path.join(columnsDir, columnName);
    const sections = [];
    
    // Read section files in this column
    const sectionFiles = fs.readdirSync(columnDir)
      .filter(file => file.endsWith('.yaml') || file.endsWith('.yml'));
    
    console.log(`  📂 Processing ${columnName}: ${sectionFiles.length} sections`);
    
    // Process each section file
    sectionFiles.forEach(sectionFile => {
      const sectionPath = path.join(columnDir, sectionFile);
      const sectionData = processYamlFile(sectionPath, columnName);
      
      if (sectionData) {
        sections.push(sectionData);
      }
    });
    
    columns.push({
      name: columnName,
      sections: sections
    });
  });
  
  // Generate the overview
  console.log('📝 Generating overview...');
  const overview = generateOverview(columns);
  
  // Write to file
  fs.writeFileSync(outputFile, overview, 'utf8');
  
  console.log(`✅ Overview generated successfully!`);
  console.log(`📄 Output file: ${outputFile}`);
  console.log(`📊 Processed ${columns.length} columns with ${columns.reduce((total, col) => total + col.sections.length, 0)} sections`);
}

// Run the script
main();
