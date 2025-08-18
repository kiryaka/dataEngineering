// Import all CSV files
import bigDataFormats from '../data/rows/bigDataFormats.csv';
import patternRecognition from '../data/rows/patternRecognition.csv';
import qualityChecks from '../data/rows/qualityChecks.csv';
import rawFiles from '../data/rows/rawFiles.csv';
import realTimeDashboards from '../data/rows/realTimeDashboards.csv';
import realTimeDelivery from '../data/rows/realTimeDelivery.csv';
import reinforcementLearning from '../data/rows/reinforcementLearning.csv';
import relationalDatabases from '../data/rows/relationalDatabases.csv';
import metadataManagement from '../data/rows/metadataManagement.csv';
import machineLearning from '../data/rows/machineLearning.csv';
import largeLanguageModels from '../data/rows/largeLanguageModels.csv';
import jobScheduling from '../data/rows/jobScheduling.csv';
import infrastructureAsCode from '../data/rows/infrastructureAsCode.csv';
import indexingPartitioning from '../data/rows/indexingPartitioning.csv';
import inMemoryDatabases from '../data/rows/inMemoryDatabases.csv';
import identityAccessManagement from '../data/rows/identityAccessManagement.csv';
import hadoopEcosystem from '../data/rows/hadoopEcosystem.csv';
import geospatialVisualization from '../data/rows/geospatialVisualization.csv';
import generativeAI from '../data/rows/generativeAI.csv';
import fileDelivery from '../data/rows/fileDelivery.csv';
import eventStores from '../data/rows/eventStores.csv';
import enterpriseLegacySystems from '../data/rows/enterpriseLegacySystems.csv';
import enterpriseLegacyBI from '../data/rows/enterpriseLegacyBI.csv';
import embeddedDashboards from '../data/rows/embeddedDashboards.csv';
import emailDelivery from '../data/rows/emailDelivery.csv';
import descriptiveAnalytics from '../data/rows/descriptiveAnalytics.csv';
import deepLearning from '../data/rows/deepLearning.csv';
import dataValidation from '../data/rows/dataValidation.csv';
import dataTransformation from '../data/rows/dataTransformation.csv';
import dataStandardization from '../data/rows/dataStandardization.csv';
import dataQualityManagement from '../data/rows/dataQualityManagement.csv';
import dataQualityEnhancement from '../data/rows/dataQualityEnhancement.csv';
import dataProfiling from '../data/rows/dataProfiling.csv';
import dataPipelineOrchestration from '../data/rows/dataPipelineOrchestration.csv';
import dataObservability from '../data/rows/dataObservability.csv';
import dataLossPrevention from '../data/rows/dataLossPrevention.csv';
import dataLineageCataloging from '../data/rows/dataLineageCataloging.csv';
import dataLineage from '../data/rows/dataLineage.csv';
import dataLakeManagement from '../data/rows/dataLakeManagement.csv';
import dataLakeFormats from '../data/rows/dataLakeFormats.csv';
import dataLakeAnalytics from '../data/rows/dataLakeAnalytics.csv';
import dataGovernancePlatforms from '../data/rows/dataGovernancePlatforms.csv';
import dataEnrichment from '../data/rows/dataEnrichment.csv';
import dataEncryption from '../data/rows/dataEncryption.csv';
import dataDiscovery from '../data/rows/dataDiscovery.csv';
import dataDictionaries from '../data/rows/dataDictionaries.csv';
import complianceAuditing from '../data/rows/complianceAuditing.csv';
import reportDistribution from '../data/rows/reportDistribution.csv';
import reportTemplates from '../data/rows/reportTemplates.csv';
import resourceManagement from '../data/rows/resourceManagement.csv';
import schemaManagement from '../data/rows/schemaManagement.csv';
import scientificVisualization from '../data/rows/scientificVisualization.csv';
import statisticalTesting from '../data/rows/statisticalTesting.csv';
import streamProcessing from '../data/rows/streamProcessing.csv';
import streamingDatabases from '../data/rows/streamingDatabases.csv';
import timeSeriesForecasting from '../data/rows/timeSeriesForecasting.csv';
import timeSeriesDatabases from '../data/rows/timeSeriesDatabases.csv';
import trendAnalysis from '../data/rows/trendAnalysis.csv';
import workflowOrchestration from '../data/rows/workflowOrchestration.csv';
import dataCatalogs from '../data/rows/dataCatalogs.csv';
import customDashboardFrameworks from '../data/rows/customDashboardFrameworks.csv';
import correlationAnalysis from '../data/rows/correlationAnalysis.csv';
import containerOrchestration from '../data/rows/containerOrchestration.csv';
import computerVision from '../data/rows/computerVision.csv';
import columnarStorage from '../data/rows/columnarStorage.csv';
import cloudNativePlatforms from '../data/rows/cloudNativePlatforms.csv';
import cloudStorage from '../data/rows/cloudStorage.csv';
import cloudPlatforms from '../data/rows/cloudPlatforms.csv';
import chartLibraries from '../data/rows/chartLibraries.csv';
import changeDataCapture from '../data/rows/changeDataCapture.csv';
import cdnServices from '../data/rows/cdnServices.csv';
import businessReports from '../data/rows/businessReports.csv';
import businessIntelligenceVisualization from '../data/rows/businessIntelligenceVisualization.csv';
import businessIntelligenceDashboards from '../data/rows/businessIntelligenceDashboards.csv';
import businessIntelligence from '../data/rows/businessIntelligence.csv';
import automatedReports from '../data/rows/automatedReports.csv';
import batchProcessing from '../data/rows/batchProcessing.csv';
import bigDataParquetORC from '../data/rows/bigDataParquetORC.csv';
import bigDataProcessing from '../data/rows/bigDataProcessing.csv';
import autoML from '../data/rows/autoML.csv';
import anomalyDetection from '../data/rows/anomalyDetection.csv';
import apiIntegration from '../data/rows/apiIntegration.csv';
import apisStreams from '../data/rows/apisStreams.csv';
import apiDelivery from '../data/rows/apiDelivery.csv';
import objectStorage from '../data/rows/objectStorage.csv';
import olapSystems from '../data/rows/olapSystems.csv';
import olapCubes from '../data/rows/olapCubes.csv';
import networkSecurity from '../data/rows/networkSecurity.csv';
import monitoringObservability from '../data/rows/monitoringObservability.csv';
import modernMLPlatforms from '../data/rows/modernMLPlatforms.csv';
import type { ComparisonData } from '../types/comparison';

// Map of row names to their CSV data
const csvDataMap: { [key: string]: string } = {
  'Big Data Formats': bigDataFormats,
  'Pattern Recognition': patternRecognition,
  'Quality Checks': qualityChecks,
  'Raw Files': rawFiles,
  'Real-time Dashboards': realTimeDashboards,
  'Real-time Delivery': realTimeDelivery,
  'Reinforcement Learning': reinforcementLearning,
  'Relational Databases': relationalDatabases,
  'Metadata Management': metadataManagement,
  'Machine Learning': machineLearning,
  'Large Language Models': largeLanguageModels,
  'Job Scheduling': jobScheduling,
  'Infrastructure as Code': infrastructureAsCode,
  'Indexing & Partitioning': indexingPartitioning,
  'In-Memory Databases': inMemoryDatabases,
  'Identity & Access Management': identityAccessManagement,
  'Hadoop Ecosystem': hadoopEcosystem,
  'Geospatial Visualization': geospatialVisualization,
  'Generative AI': generativeAI,
  'File Delivery': fileDelivery,
  'Event Stores': eventStores,
  'Enterprise Legacy Systems': enterpriseLegacySystems,
  'Enterprise Legacy BI': enterpriseLegacyBI,
  'Embedded Dashboards': embeddedDashboards,
  'Email Delivery': emailDelivery,
  'Descriptive Analytics': descriptiveAnalytics,
  'Deep Learning': deepLearning,
  'Data Validation': dataValidation,
  'Data Transformation': dataTransformation,
  'Data Standardization': dataStandardization,
  'Data Quality Management': dataQualityManagement,
  'Data Quality Enhancement': dataQualityEnhancement,
  'Data Profiling': dataProfiling,
  'Data Pipeline Orchestration': dataPipelineOrchestration,
  'Data Observability': dataObservability,
  'Data Loss Prevention': dataLossPrevention,
  'Data Lineage & Cataloging': dataLineageCataloging,
  'Data Lineage': dataLineage,
  'Data Lake Management': dataLakeManagement,
  'Data Lake Formats': dataLakeFormats,
  'Data Lake Analytics': dataLakeAnalytics,
  'Data Governance Platforms': dataGovernancePlatforms,
  'Data Enrichment': dataEnrichment,
  'Data Encryption': dataEncryption,
  'Data Discovery': dataDiscovery,
  'Data Dictionaries': dataDictionaries,
  'Compliance & Auditing': complianceAuditing,
  'Report Distribution': reportDistribution,
  'Report Templates': reportTemplates,
  'Resource Management': resourceManagement,
  'Schema Management': schemaManagement,
  'Scientific Visualization': scientificVisualization,
  'Statistical Testing': statisticalTesting,
  'Stream Processing': streamProcessing,
  'Streaming Databases': streamingDatabases,
  'Time Series Forecasting': timeSeriesForecasting,
  'Time-Series Databases': timeSeriesDatabases,
  'Trend Analysis': trendAnalysis,
  'Workflow Orchestration': workflowOrchestration,
  'Data Catalogs': dataCatalogs,
  'Custom Dashboard Frameworks': customDashboardFrameworks,
  'Correlation Analysis': correlationAnalysis,
  'Container Orchestration': containerOrchestration,
  'Computer Vision': computerVision,
  'Columnar Storage': columnarStorage,
  'Cloud-Native Platforms': cloudNativePlatforms,
  'Cloud Storage': cloudStorage,
  'Cloud Platforms': cloudPlatforms,
  'Chart Libraries': chartLibraries,
  'Change Data Capture': changeDataCapture,
  'CDN Services': cdnServices,
  'Business Reports': businessReports,
  'Business Intelligence Visualization': businessIntelligenceVisualization,
  'Business Intelligence Dashboards': businessIntelligenceDashboards,
  'Business Intelligence': businessIntelligence,
  'Automated Reports': automatedReports,
  'Batch Processing': batchProcessing,
  'Big Data (Parquet, ORC)': bigDataParquetORC,
  'Big Data Processing': bigDataProcessing,
  'AutoML': autoML,
  'Anomaly Detection': anomalyDetection,
  'API Integration': apiIntegration,
  'APIs & Streams': apisStreams,
  'API Delivery': apiDelivery,
  'Object Storage': objectStorage,
  'OLAP Systems': olapSystems,
  'OLAP Cubes': olapCubes,
  'Network Security': networkSecurity,
  'Monitoring & Observability': monitoringObservability,
  'Modern ML Platforms': modernMLPlatforms,
};

export const parseCSV = (csvText: string): ComparisonData[] => {
  const lines = csvText.trim().split('\n');
  if (lines.length < 2) return [];

  const headers = lines[0].split(',').map(h => h.trim());
  const data: ComparisonData[] = [];

  for (let i = 1; i < lines.length; i++) {
    const values = lines[i].split(',').map(v => v.trim());
    const row: ComparisonData = { feature: values[0] };
    
    for (let j = 1; j < headers.length && j < values.length; j++) {
      row[headers[j]] = values[j];
    }
    
    data.push(row);
  }

  return data;
};

export const getComparisonData = (rowName: string): ComparisonData[] | null => {
  const csvText = csvDataMap[rowName];
  if (!csvText) return null;
  
  return parseCSV(csvText);
};

export const getAvailableComparisons = (): string[] => {
  return Object.keys(csvDataMap);
};
