#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import yaml from 'js-yaml';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Function to generate structural overview
function generateStructuralOverview(columnsData) {
  let overview = `# Modern Data Platform Architecture - Structural Overview
# Generated on: ${new Date().toISOString()}
# Format: Column -> Section -> Row -> Tools with IDs

`;
  
  // Process each column
  columnsData.forEach(column => {
    overview += `${column.name}:\n`;
    
    column.sections.forEach(section => {
      overview += `  ${section.section_name}:\n`;
      
      section.items.forEach(item => {
        if (typeof item === 'object' && 'tools' in item) {
          // Detailed item with tools
          overview += `    ${item.name}:\n`;
          if (item.tools && item.tools.length > 0) {
            item.tools.forEach(tool => {
              const toolId = tool.name.toLowerCase().replace(/[^a-z0-9]/g, '_');
              overview += `      ${toolId}:\n`;
              overview += `        toolId: "${toolId}"\n`;
              overview += `        name: "${tool.name}"\n`;
            });
          }
        } else {
          // Simple string item
          const itemId = String(item).toLowerCase().replace(/[^a-z0-9]/g, '_');
          overview += `    ${itemId}:\n`;
          overview += `      toolId: "${itemId}"\n`;
          overview += `      name: "${item}"\n`;
        }
      });
      
      overview += '\n';
    });
    
    overview += '\n';
  });
  
  // Add metadata section
  overview += `metadata:
  total_columns: ${columnsData.length}
  total_sections: ${columnsData.reduce((total, col) => total + col.sections.length, 0)}
  total_items: ${columnsData.reduce((total, col) => 
    total + col.sections.reduce((secTotal, sec) => secTotal + sec.items.length, 0), 0
  )}
  total_tools: ${columnsData.reduce((total, col) => 
    total + col.sections.reduce((secTotal, sec) => 
      secTotal + sec.items.reduce((itemTotal, item) => 
        itemTotal + (typeof item === 'object' && 'tools' in item ? item.tools.length : 1), 0
      ), 0
    ), 0
  )}
  generated_at: "${new Date().toISOString()}"
  version: "structural_v1"
`;
  
  return overview;
}

// Function to read and parse YAML file
function readYamlFile(filePath) {
  try {
    const content = fs.readFileSync(filePath, 'utf8');
    return yaml.load(content);
  } catch (error) {
    console.error(`❌ Error reading ${filePath}:`, error.message);
    return null;
  }
}

// Function to scan and process all YAML files
function processAllYamlFiles() {
  const columnsDir = path.join(__dirname, '..', 'src', 'data', 'columns');
  const results = {
    processed: [],
    errors: []
  };
  
  console.log('🔄 Processing YAML files for structural overview...\n');
  
  if (!fs.existsSync(columnsDir)) {
    console.error('❌ Columns directory not found:', columnsDir);
    return;
  }
  
  try {
    // Read all YAML files
    const analysisAiModels = readYamlFile(path.join(columnsDir, 'analysis', 'ai_models.yaml'));
    const analysisInsights = readYamlFile(path.join(columnsDir, 'analysis', 'insights.yaml'));
    const analysisPredictions = readYamlFile(path.join(columnsDir, 'analysis', 'predictions.yaml'));
    const analysisStatistics = readYamlFile(path.join(columnsDir, 'analysis', 'statistics.yaml'));
    
    const enablersGovernance = readYamlFile(path.join(columnsDir, 'enablers', 'governance.yaml'));
    const enablersInfrastructure = readYamlFile(path.join(columnsDir, 'enablers', 'infrastructure.yaml'));
    const enablersOrchestration = readYamlFile(path.join(columnsDir, 'enablers', 'orchestration.yaml'));
    const enablersSecurity = readYamlFile(path.join(columnsDir, 'enablers', 'security.yaml'));
    
    const etlCleansing = readYamlFile(path.join(columnsDir, 'etl', 'cleansing.yaml'));
    const etlEnrichment = readYamlFile(path.join(columnsDir, 'etl', 'enrichment.yaml'));
    const etlIngestion = readYamlFile(path.join(columnsDir, 'etl', 'ingestion.yaml'));
    const etlSources = readYamlFile(path.join(columnsDir, 'etl', 'sources.yaml'));
    
    const reportingDashboards = readYamlFile(path.join(columnsDir, 'reporting', 'dashboards.yaml'));
    const reportingDelivery = readYamlFile(path.join(columnsDir, 'reporting', 'delivery.yaml'));
    const reportingReports = readYamlFile(path.join(columnsDir, 'reporting', 'reports.yaml'));
    const reportingVisualizations = readYamlFile(path.join(columnsDir, 'reporting', 'visualizations.yaml'));
    
    const storageDataLake = readYamlFile(path.join(columnsDir, 'storage', 'data_lake.yaml'));
    const storageDataWarehouse = readYamlFile(path.join(columnsDir, 'storage', 'data_warehouse.yaml'));
    const storageMetadata = readYamlFile(path.join(columnsDir, 'storage', 'metadata.yaml'));
    const storageRealTime = readYamlFile(path.join(columnsDir, 'storage', 'real_time.yaml'));
    
    // Helper function to extract sections from YAML files
    const extractSections = (yamlFile) => {
      if (!yamlFile) return [];
      if (yamlFile.sections && Array.isArray(yamlFile.sections)) {
        return yamlFile.sections;
      }
      if (yamlFile.section_name && yamlFile.items) {
        return [yamlFile];
      }
      return [];
    };
    
    // Assemble the data structure
    const columnsData = [
      {
        name: 'Analysis',
        sections: [
          ...extractSections(analysisAiModels),
          ...extractSections(analysisInsights),
          ...extractSections(analysisPredictions),
          ...extractSections(analysisStatistics),
        ]
      },
      {
        name: 'Enablers',
        sections: [
          ...extractSections(enablersGovernance),
          ...extractSections(enablersInfrastructure),
          ...extractSections(enablersOrchestration),
          ...extractSections(enablersSecurity),
        ]
      },
      {
        name: 'ETL',
        sections: [
          ...extractSections(etlCleansing),
          ...extractSections(etlEnrichment),
          ...extractSections(etlIngestion),
          ...extractSections(etlSources),
        ]
      },
      {
        name: 'Reporting',
        sections: [
          ...extractSections(reportingDashboards),
          ...extractSections(reportingDelivery),
          ...extractSections(reportingReports),
          ...extractSections(reportingVisualizations),
        ]
      },
      {
        name: 'Storage',
        sections: [
          ...extractSections(storageDataLake),
          ...extractSections(storageDataWarehouse),
          ...extractSections(storageMetadata),
          ...extractSections(storageRealTime),
        ]
      }
    ];
    
    // Generate the structural overview
    const overview = generateStructuralOverview(columnsData);
    
    // Write to AI context folder
    const outputPath = path.join(__dirname, '..', 'ai-context', 'architecture-structural.yaml');
    fs.writeFileSync(outputPath, overview, 'utf8');
    
    console.log('✅ Structural overview generated successfully!');
    console.log(`📁 Output: ${outputPath}`);
    console.log(`📊 Processed ${columnsData.length} columns`);
    
    // Show sample of the structure
    console.log('\n📋 STRUCTURE PREVIEW:');
    console.log('====================');
    console.log('Analysis:');
    console.log('  AI Models:');
    console.log('    Large Language Models:');
    console.log('      gpt_4:');
    console.log('        toolId: "gpt_4"');
    console.log('        name: "GPT-4"');
    
  } catch (error) {
    console.error('❌ Error processing YAML files:', error.message);
    results.errors.push({ error: error.message });
  }
  
  return results;
}

// Run the processing
processAllYamlFiles();
