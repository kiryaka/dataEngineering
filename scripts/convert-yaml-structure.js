#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Function to convert old YAML structure to new structure
function convertYamlStructure(filePath) {
  try {
    const content = fs.readFileSync(filePath, 'utf8');
    
    // Check if already has new structure
    if (content.includes('sections:') && content.includes('- section_name:')) {
      return { converted: false, reason: 'Already has new structure' };
    }
    
    // Check if has old structure
    if (!content.includes('section_name:') || !content.includes('items:')) {
      return { converted: false, reason: 'No recognizable structure' };
    }
    
    // Extract the section name and items
    const sectionNameMatch = content.match(/section_name:\s*"([^"]+)"/);
    const sectionName = sectionNameMatch ? sectionNameMatch[1] : 'Default Section';
    
    // Find the items section
    const itemsStart = content.indexOf('items:');
    if (itemsStart === -1) {
      return { converted: false, reason: 'No items section found' };
    }
    
    // Extract everything from items onwards and properly indent it
    const itemsContent = content.substring(itemsStart);
    
    // Split into lines and indent each line properly
    const lines = itemsContent.split('\n');
    const indentedLines = lines.map((line, index) => {
      if (index === 0) {
        // First line is 'items:', keep it as is
        return line;
      }
      if (line.trim() === '') {
        // Empty line, keep it
        return line;
      }
      // Add 4 spaces of indentation to each content line
      return '    ' + line;
    });
    
    const indentedItemsContent = indentedLines.join('\n');
    
    // Create new structure
    const newContent = `# ${sectionName.toLowerCase().replace(/\s+/g, '_')} components
sections:
  - section_name: "${sectionName}"
${indentedItemsContent}`;
    
    // Write the converted content
    fs.writeFileSync(filePath, newContent, 'utf8');
    
    return { converted: true, reason: 'Successfully converted' };
  } catch (error) {
    return { converted: false, reason: `Error: ${error.message}` };
  }
}

// Function to scan and convert all YAML files
function convertAllYamlFiles() {
  const columnsDir = path.join(__dirname, '..', 'src', 'data', 'columns');
  const results = {
    converted: [],
    skipped: [],
    errors: []
  };
  
  console.log('🔄 Converting YAML files to new nested structure...\n');
  
  if (!fs.existsSync(columnsDir)) {
    console.error('❌ Columns directory not found:', columnsDir);
    return;
  }
  
  // Read column directories
  const columnDirs = fs.readdirSync(columnsDir, { withFileTypes: true })
    .filter(dirent => dirent.isDirectory())
    .map(dirent => dirent.name);
  
  console.log(`📁 Found columns: ${columnDirs.join(', ')}\n`);
  
  // Process each column
  columnDirs.forEach(columnName => {
    const columnDir = path.join(columnsDir, columnName);
    console.log(`📂 Processing ${columnName}:`);
    
    // Read section files in this column
    const sectionFiles = fs.readdirSync(columnDir)
      .filter(file => file.endsWith('.yaml') || file.endsWith('.yml'));
    
    sectionFiles.forEach(fileName => {
      const filePath = path.join(columnDir, fileName);
      const relativePath = path.relative(process.cwd(), filePath);
      
      console.log(`  ${fileName}: `);
      
      const result = convertYamlStructure(filePath);
      
      if (result.converted) {
        results.converted.push(relativePath);
        console.log(`    ✅ Converted`);
      } else if (result.reason.includes('Already has new structure')) {
        results.skipped.push(relativePath);
        console.log(`    ⏭️  Skipped (already new structure)`);
      } else {
        results.errors.push({ file: relativePath, reason: result.reason });
        console.log(`    ❌ ${result.reason}`);
      }
    });
    
    console.log('');
  });
  
  // Summary
  console.log('📊 CONVERSION SUMMARY:');
  console.log('========================');
  console.log(`✅ CONVERTED (${results.converted.length} files):`);
  results.converted.forEach(file => console.log(`   ${file}`));
  
  if (results.skipped.length > 0) {
    console.log(`\n⏭️  SKIPPED (${results.skipped.length} files):`);
    results.skipped.forEach(file => console.log(`   ${file}`));
  }
  
  if (results.errors.length > 0) {
    console.log(`\n❌ ERRORS (${results.errors.length} files):`);
    results.errors.forEach(error => console.log(`   ${error.file}: ${error.reason}`));
  }
  
  console.log('\n📋 NEXT STEPS:');
  if (results.converted.length > 0) {
    console.log(`   • ${results.converted.length} files converted to new structure`);
    console.log('   • Run "npm run check-yaml" to verify all files are consistent');
    console.log('   • Test the app to ensure it works with the new structure');
  }
  
  if (results.errors.length > 0) {
    console.log('   • Fix any conversion errors before proceeding');
  }
  
  if (results.converted.length === 0 && results.errors.length === 0) {
    console.log('   • All files are already using the new structure! 🎉');
  }
}

// Run the conversion
convertAllYamlFiles();
