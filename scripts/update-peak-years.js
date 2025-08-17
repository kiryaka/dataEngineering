#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Function to update peak_year from 2023 to * in a YAML file
function updatePeakYear(filePath) {
  try {
    const content = fs.readFileSync(filePath, 'utf8');
    
    // Check if file contains peak_year: 2023
    if (!content.includes('peak_year: 2023')) {
      return { updated: false, reason: 'No peak_year: 2023 found' };
    }
    
    // Replace all occurrences of peak_year: 2023 with peak_year: *
    const updatedContent = content.replace(/peak_year:\s*2023/g, 'peak_year: "*"');
    
    // Count how many replacements were made
    const originalCount = (content.match(/peak_year:\s*2023/g) || []).length;
    const updatedCount = (updatedContent.match(/peak_year:\s*"\*"/g) || []).length;
    
    // Write the updated content
    fs.writeFileSync(filePath, updatedContent, 'utf8');
    
    return { 
      updated: true, 
      reason: `Updated ${originalCount} peak_year entries from 2023 to *`,
      count: originalCount
    };
  } catch (error) {
    return { updated: false, reason: `Error: ${error.message}` };
  }
}

// Function to scan and update all YAML files
function updateAllYamlFiles() {
  const columnsDir = path.join(__dirname, '..', 'src', 'data', 'columns');
  const results = {
    updated: [],
    skipped: [],
    errors: [],
    totalUpdated: 0
  };
  
  console.log('🔄 Updating peak_year from 2023 to * in all YAML files...\n');
  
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
      
      const result = updatePeakYear(filePath);
      
      if (result.updated) {
        results.updated.push({ file: relativePath, count: result.count });
        results.totalUpdated += result.count;
        console.log(`    ✅ ${result.reason}`);
      } else if (result.reason.includes('No peak_year: 2023 found')) {
        results.skipped.push(relativePath);
        console.log(`    ⏭️  No updates needed`);
      } else {
        results.errors.push({ file: relativePath, reason: result.reason });
        console.log(`    ❌ ${result.reason}`);
      }
    });
    
    console.log('');
  });
  
  // Summary
  console.log('📊 UPDATE SUMMARY:');
  console.log('==================');
  console.log(`✅ UPDATED (${results.updated.length} files):`);
  results.updated.forEach(item => console.log(`   ${item.file}: ${item.count} entries updated`));
  
  if (results.skipped.length > 0) {
    console.log(`\n⏭️  SKIPPED (${results.skipped.length} files):`);
    results.skipped.forEach(file => console.log(`   ${file}`));
  }
  
  if (results.errors.length > 0) {
    console.log(`\n❌ ERRORS (${results.errors.length} files):`);
    results.errors.forEach(error => console.log(`   ${error.file}: ${error.reason}`));
  }
  
  console.log(`\n🎯 TOTAL ENTRIES UPDATED: ${results.totalUpdated}`);
  
  console.log('\n📋 NEXT STEPS:');
  if (results.totalUpdated > 0) {
    console.log(`   • ${results.totalUpdated} peak_year entries updated from 2023 to *`);
    console.log('   • All tools now properly indicate "currently active" status');
    console.log('   • Ready for commit and new version tag');
  }
  
  if (results.errors.length > 0) {
    console.log('   • Fix any update errors before proceeding');
  }
  
  if (results.totalUpdated === 0) {
    console.log('   • No files needed updates - all peak_year entries are already correct! 🎉');
  }
}

// Run the update
updateAllYamlFiles();
