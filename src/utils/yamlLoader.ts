import type { ColumnData, SectionData } from '../types/architecture';

// Import all YAML files
import enablersInfrastructure from '../data/columns/enablers/infrastructure.yaml';
import enablersSecurity from '../data/columns/enablers/security.yaml';
import enablersGovernance from '../data/columns/enablers/governance.yaml';
import enablersOrchestration from '../data/columns/enablers/orchestration.yaml';

import etlSources from '../data/columns/etl/sources.yaml';
import etlCleansing from '../data/columns/etl/cleansing.yaml';
import etlIngestion from '../data/columns/etl/ingestion.yaml';
import etlEnrichment from '../data/columns/etl/enrichment.yaml';

import storageDataLake from '../data/columns/storage/data_lake.yaml';
import storageDataWarehouse from '../data/columns/storage/data_warehouse.yaml';
import storageRealTime from '../data/columns/storage/real_time.yaml';
import storageMetadata from '../data/columns/storage/metadata.yaml';

import analysisStatistics from '../data/columns/analysis/statistics.yaml';
import analysisInsights from '../data/columns/analysis/insights.yaml';
import analysisPredictions from '../data/columns/analysis/predictions.yaml';
import analysisAiModels from '../data/columns/analysis/ai_models.yaml';

import reportingDashboards from '../data/columns/reporting/dashboards.yaml';
import reportingReports from '../data/columns/reporting/reports.yaml';
import reportingVisualizations from '../data/columns/reporting/visualizations.yaml';
import reportingDelivery from '../data/columns/reporting/delivery.yaml';

export const loadArchitectureData = (): ColumnData[] => {
  return [
    {
      name: 'Enablers',
      sections: [
        enablersInfrastructure as SectionData,
        enablersSecurity as SectionData,
        enablersGovernance as SectionData,
        enablersOrchestration as SectionData,
      ]
    },
    {
      name: 'ETL',
      sections: [
        etlSources as SectionData,
        etlCleansing as SectionData,
        etlIngestion as SectionData,
        etlEnrichment as SectionData,
      ]
    },
    {
      name: 'Storage',
      sections: [
        storageDataLake as SectionData,
        storageDataWarehouse as SectionData,
        storageRealTime as SectionData,
        storageMetadata as SectionData,
      ]
    },
    {
      name: 'Analysis',
      sections: [
        analysisStatistics as SectionData,
        analysisInsights as SectionData,
        analysisPredictions as SectionData,
        analysisAiModels as SectionData,
      ]
    },
    {
      name: 'Reporting',
      sections: [
        reportingDashboards as SectionData,
        reportingReports as SectionData,
        reportingVisualizations as SectionData,
        reportingDelivery as SectionData,
      ]
    }
  ];
};
