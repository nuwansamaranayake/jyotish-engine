/**
 * Vedic Astrology API Clients
 * 
 * Connects to the 7 working v1 APIs with proper data contracts:
 * 1. D1 Chart
 * 2. Divisional Charts
 * 3. Dashas (Vimshottari)
 * 4. Transits
 * 5. KP Astrology
 * 6. Ashtakavarga
 * 7. Yogas & Doshas
 */

import { apiClient } from './client';

// ============= TYPE DEFINITIONS =============

export interface BirthData {
  name: string;
  birth_datetime: string; // ISO 8601 format: "1990-05-15T10:30:00"
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string; // IANA timezone: "Asia/Kolkata"
  ayanamsa_type?: string; // Default: "LAHIRI"
}

// ============= 1. D1 CHART API =============

export const d1ChartAPI = {
  /**
   * Generate D1 Birth Chart
   * Endpoint: POST /api/v1/charts/generate
   */
  async generate(birthData: BirthData) {
    // Backend expects flat birth data fields
    const response = await apiClient.post('/charts/generate', birthData);
    return response.data;
  },
};

// ============= 2. DIVISIONAL CHARTS API =============

export const divisionalChartsAPI = {
  /**
   * Calculate Divisional Charts (D1-D60)
   * Endpoint: POST /api/v1/divisional/calculate
   */
  async calculate(birthData: BirthData, charts?: string[]) {
    const response = await apiClient.post('/divisional/calculate', {
      birth_data: birthData,
      charts: charts, // Optional: ['D9', 'D10'] or null for all
    });
    return response.data;
  },

  /**
   * Get available charts info
   * Endpoint: GET /api/v1/divisional/info
   */
  async getInfo() {
    const response = await apiClient.get('/api/v1/divisional/info');
    return response.data;
  },
};

// ============= 3. DASHAS API =============

export const dashasAPI = {
  /**
   * Calculate Vimshottari Dasha
   * Endpoint: POST /api/v1/dashas/vimshottari/calculate
   */
  async calculateVimshottari(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/dashas/vimshottari/calculate', {
      birth_data: birthData,
    });
    return response.data;
  },

  /**
   * Calculate Yogini Dasha
   * Endpoint: POST /api/v1/dashas/yogini/calculate
   */
  async calculateYogini(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/dashas/yogini/calculate', {
      birth_data: birthData,
    });
    return response.data;
  },

  /**
   * Calculate Chara Dasha
   * Endpoint: POST /api/v1/dashas/chara/calculate
   */
  async calculateChara(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/dashas/chara/calculate', {
      birth_data: birthData,
    });
    return response.data;
  },
};

// ============= 4. TRANSITS API =============

export const transitsAPI = {
  /**
   * Calculate Current Transits
   * Endpoint: POST /api/v1/transits/current
   */
  async calculateCurrent(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/transits/current', {
      birth_data: birthData,
    });
    return response.data;
  },

  /**
   * Calculate Transits for Date Range
   * Endpoint: POST /api/v1/transits/range
   */
  async calculateRange(birthData: BirthData, startDate: string, endDate: string) {
    const response = await apiClient.post('/api/v1/transits/range', {
      birth_data: birthData,
      start_date: startDate,
      end_date: endDate,
    });
    return response.data;
  },
};

// ============= 5. KP ASTROLOGY API =============

export const kpAPI = {
  /**
   * KP Analysis
   * Endpoint: POST /api/v1/kp/analyze
   */
  async analyze(
    birthData: BirthData,
    options?: {
      include_cusps?: boolean;
      include_ruling_planets?: boolean;
      include_significators?: boolean;
    }
  ) {
    const response = await apiClient.post('/api/v1/kp/analyze', {
      ...birthData,
      include_cusps: options?.include_cusps ?? true,
      include_ruling_planets: options?.include_ruling_planets ?? true,
      include_significators: options?.include_significators ?? true,
    });
    return response.data;
  },
};

// ============= 6. ASHTAKAVARGA API =============

export const ashtakavargaAPI = {
  /**
   * Calculate Ashtakavarga
   * Endpoint: POST /api/v1/ashtakavarga/calculate
   */
  async calculate(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/ashtakavarga/calculate', {
      birth_data: birthData,
    });
    return response.data;
  },
};

// ============= 7. YOGAS & DOSHAS API =============

export const yogasAPI = {
  /**
   * Detect All Yogas and Doshas
   * Endpoint: POST /api/v1/yogas/detect-all
   */
  async detectAll(birthData: BirthData) {
    const response = await apiClient.post('/api/v1/yogas/detect-all', birthData);
    return response.data;
  },
};

// ============= COMPREHENSIVE DOWNLOAD =============

export const comprehensiveAPI = {
  /**
   * Download Complete Chart as JSON
   * Endpoint: POST /api/v1/comprehensive/generate/download
   */
  async downloadJSON(birthData: BirthData) {
    const response = await apiClient.post(
      '/api/v1/comprehensive/generate/download',
      {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        location_name: birthData.location_name,
        timezone: birthData.timezone,
        ayanamsa_type: birthData.ayanamsa_type || 'lahiri',
      },
      {
        responseType: 'blob',
      }
    );
    return response.data;
  },

  /**
   * Generate Comprehensive Chart
   * Endpoint: POST /api/v1/comprehensive/generate
   */
  async generate(birthData: BirthData, options?: {
    include_dasha_systems?: string[];
    include_charts?: string[];
    include_kp?: boolean;
    include_nadi?: boolean;
    include_varshaphal?: boolean;
    varshaphal_year?: number;
  }) {
    const response = await apiClient.post('/api/v1/comprehensive/generate', {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      ayanamsa_type: birthData.ayanamsa_type || 'lahiri',
      ...options,
    });
    return response.data;
  },
};

// ============= UTILITY FUNCTIONS =============

/**
 * Convert frontend birth data format to API format
 */
export function formatBirthDataForAPI(data: any): BirthData {
  return {
    name: data.name || 'Unknown',
    birth_datetime: data.birthDatetime || data.birth_datetime,
    latitude: data.latitude,
    longitude: data.longitude,
    location_name: data.locationName || data.location_name,
    timezone: data.timezone,
    ayanamsa_type: data.ayanamsaType || data.ayanamsa_type || 'LAHIRI',
  };
}

/**
 * Health check for all APIs
 */
export async function healthCheck() {
  try {
    const response = await apiClient.get('/health');
    return response.data;
  } catch (error) {
    console.error('Health check failed:', error);
    throw error;
  }
}
