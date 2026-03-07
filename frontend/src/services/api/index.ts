/**
 * API Services Entry Point
 * 
 * Exports all Vedic Astrology API clients
 */

export { apiClient } from './client';

export {
  // API Clients
  d1ChartAPI,
  divisionalChartsAPI,
  dashasAPI,
  transitsAPI,
  kpAPI,
  ashtakavargaAPI,
  yogasAPI,
  comprehensiveAPI,
  
  // Types
  type BirthData,
  
  // Utilities
  formatBirthDataForAPI,
  healthCheck,
} from './vedic-apis';
