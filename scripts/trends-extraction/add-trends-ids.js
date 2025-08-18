import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import yaml from 'js-yaml';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Function to recursively add 'id' property to all tools
function addTrendsIdToTools(obj) {
  if (typeof obj === 'object' && obj !== null) {
    if (obj.tools && Array.isArray(obj.tools)) {
      // This is a detailed item with tools array
      obj.tools.forEach(tool => {
        if (tool && typeof tool === 'object') {
          // Add trends_id property if it doesn't exist
          if (!tool.hasOwnProperty('trends_id')) {
            tool.trends_id = null;
          }
        }
      });
    }
    
    // Recursively process all object properties
    Object.values(obj).forEach(value => {
      addTrendsIdToTools(value);
    });
  }
}

// Function to process a single YAML file
function processYamlFile(filePath) {
  try {
    console.log(`Processing: ${filePath}`);
    
    // Read and parse YAML file
    const content = fs.readFileSync(filePath, 'utf8');
    const data = yaml.load(content);
    
    // Add trends_id to all tools
    addTrendsIdToTools(data);
    
    // Write back to file with proper formatting
    const updatedContent = yaml.dump(data, {
      indent: 2,
      lineWidth: 120,
      noRefs: true
    });
    
    fs.writeFileSync(filePath, updatedContent, 'utf8');
    console.log(`✅ Updated: ${filePath}`);
    
    return true;
  } catch (error) {
    console.error(`❌ Error processing ${filePath}:`, error.message);
    return false;
  }
}

// Function to scan and process all YAML files
function processAllYamlFiles() {
  const columnsDir = path.join(__dirname, '..', 'src', 'data', 'columns');
  
  if (!fs.existsSync(columnsDir)) {
    console.error(`❌ Columns directory not found: ${columnsDir}`);
    return;
  }
  
  let processedCount = 0;
  let errorCount = 0;
  
  // Get all subdirectories (storage, enablers, etl, etc.)
  const subdirs = fs.readdirSync(columnsDir, { withFileTypes: true })
    .filter(dirent => dirent.isDirectory())
    .map(dirent => dirent.name);
  
  console.log(`Found ${subdirs.length} column directories: ${subdirs.join(', ')}`);
  
  subdirs.forEach(subdir => {
    const subdirPath = path.join(columnsDir, subdir);
    
    // Look for YAML files directly in the column directory
    const yamlFiles = fs.readdirSync(subdirPath)
      .filter(file => file.endsWith('.yaml'));
    
    console.log(`\nProcessing ${subdir} (${yamlFiles.length} files):`);
    
    yamlFiles.forEach(file => {
      const filePath = path.join(subdirPath, file);
      const success = processYamlFile(filePath);
      
      if (success) {
        processedCount++;
      } else {
        errorCount++;
      }
    });
  });
  
  console.log(`\n📊 Summary:`);
  console.log(`✅ Successfully processed: ${processedCount} files`);
  if (errorCount > 0) {
    console.log(`❌ Errors: ${errorCount} files`);
  }
  console.log(`\nAll tools now have 'trends_id: null' property ready for Python script to populate.`);
}

// Run the processing
processAllYamlFiles();
