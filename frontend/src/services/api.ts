/**
 * API Client Configuration
 */

import axios from 'axios';
import type { ChartGenerationRequest, ChartResponse } from '../types/chart.types';

// API base URL: env var > localhost for dev > origin-relative for production
const API_ROOT = import.meta.env.VITE_API_URL
    || (window.location.hostname === 'localhost'
        ? 'http://localhost:4200'
        : window.location.origin);

const API_BASE = `${API_ROOT}/api/v1`;

console.log('API Configuration loaded:', { apiUrl: API_BASE });

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000, // 30 seconds for complex calculations
  headers: {
    'Content-Type': 'application/json',
  },
});

// Response interceptor - Handle common error cases
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 429) {
      console.error('Rate Limit Exceeded: Too many requests');
      const detail = error.response?.data?.detail || 'Rate limit exceeded';
      console.error(detail);
      error.userMessage = 'Rate limit exceeded. Please try again later.';
    } else {
      console.error('API Error:', error.response?.data || error.message);
      error.userMessage = error.response?.data?.detail || 'An error occurred while processing your request.';
    }

    return Promise.reject(error);
  }
);

// Chart API methods
export const chartAPI = {
  /**
   * Generate a birth chart
   * @param birthData Birth data for chart generation
   * @returns Chart response with planetary positions and houses
   */
  async generateChart(birthData: ChartGenerationRequest): Promise<ChartResponse> {
    const response = await api.post<ChartResponse>('/charts/generate', birthData);
    return response.data;
  },

  /**
   * Health check for charts API
   * @returns Health status
   */
  async healthCheck(): Promise<any> {
    const response = await api.get('/charts/health');
    return response.data;
  },
};

// Dasha API methods
export const dashaAPI = {
  /**
   * Calculate Vimshottari Dasha (API v2)
   */
  async calculate(moonLongitude: number, birthDatetime: string, numMahadashas: number = 9): Promise<any> {
    const response = await api.post('/dashas/vimshottari/calculate', {
      moon_longitude: moonLongitude,
      birth_datetime: birthDatetime,
      num_mahadashas: numMahadashas,
    });
    return response.data;
  },

  /**
   * Get Vimshottari dasha on a specific date (API v2)
   */
  async getCurrent(moonLongitude: number, birthDatetime: string, currentDate?: string): Promise<any> {
    const birthDate = birthDatetime?.slice(0, 10); // YYYY-MM-DD
    const targetDate = (currentDate || new Date().toISOString()).slice(0, 10);
    const response = await api.get('/dashas/vimshottari-on-date', {
      params: {
        birth_date: birthDate,
        moon_longitude: moonLongitude,
        target_date: targetDate,
      },
    });
    return response.data;
  },
};

// Divisional Charts API methods
export const divisionalAPI = {
  /**
   * Calculate divisional charts
   */
  async calculate(planetaryPositions: any, charts?: string[]): Promise<any> {
    const response = await api.post('/divisional/calculate', {
      planetary_positions: planetaryPositions,
      charts: charts,
    });
    return response.data;
  },

  /**
   * Get available chart info
   */
  async getInfo(): Promise<any> {
    const response = await api.get('/divisional/info');
    return response.data;
  },
};

// Comprehensive API methods
export const comprehensiveAPI = {
  /**
   * Generate comprehensive chart with all calculations
   * @param birthData Birth data for chart generation
   * @returns Complete comprehensive chart data
   * 
   * Note: By default, includes all 3 dasha systems (Vimshottari, Yogini, Chara).
   * Also includes Brigu utilities by default.
   * To enable Varshaphal, set include_varshaphal: true and varshaphal_year.
   */
  async generate(birthData: any): Promise<any> {
    // Ensure Brigu utilities are enabled by default (can be overridden)
    // Varshaphal is loaded on-demand via button click
    const requestData = {
      ...birthData,
      include_brigu_utilities: birthData.include_brigu_utilities !== undefined ? birthData.include_brigu_utilities : true,
      // Only include Varshaphal if explicitly requested
      include_varshaphal: birthData.include_varshaphal || false,
      varshaphal_year: birthData.varshaphal_year || new Date().getFullYear()
    };
    
    const response = await api.post('/comprehensive/generate', requestData);
    return response.data;
  },

  /**
   * Download comprehensive chart as JSON file
   * @param birthData Birth data for chart generation
   * @returns Blob for file download
   * 
   * Note: Downloaded file includes all 3 dasha systems by default.
   */
  async downloadJSON(birthData: any): Promise<Blob> {
    const response = await api.post('/comprehensive/generate/download', birthData, {
      responseType: 'blob',
    });
    return response.data;
  },

  /**
   * Get comprehensive chart schema
   * @returns JSON schema for comprehensive chart
   */
  async getSchema(): Promise<any> {
    const response = await api.get('/comprehensive/schema');
    return response.data;
  },
};

// Bhava Chart API methods
export const bhavaAPI = {
  /**
   * Calculate Bhava (House) chart
   * @param ascendantDegree Ascendant degree (0-360)
   * @param planets Array of planet positions
   * @param houseSystem House system to use (whole_sign, equal_house)
   * @param chartId Optional chart ID for comparison
   * @returns Bhava chart with house analysis
   */
  async calculate(ascendantDegree: number, planets: any[], houseSystem: string = 'whole_sign', chartId?: string): Promise<any> {
    // Bhava exposed under v1 for UI – send as JSON body (not query params)
    const response = await api.post('/bhava/calculate', {
      ascendant_degree: ascendantDegree,
      planets,
      house_system: houseSystem,
      chart_id: chartId,
    });
    return response.data;
  },

  /**
   * Calculate Bhava chart directly from birth data (simpler for UI).
   */
  async calculateFromBirthData(birthData: {
    name: string;
    birth_datetime: string;
    latitude: number;
    longitude: number;
    location_name: string;
    timezone: string;
    ayanamsa?: string;
    house_system?: string;
  }): Promise<any> {
    const response = await api.post('/bhava/calculate', {
      birth_data: {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        location_name: birthData.location_name,
        timezone: birthData.timezone,
        ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
        house_system: birthData.house_system || 'W',
      },
      house_system: 'equal_house',
    });
    return response.data;
  },

  /**
   * Get Bhava chart reference information
   * @returns House significations and calculation methods
   */
  async getReference(): Promise<any> {
    const response = await api.get('/bhava/reference');
    return response.data;
  },
};

// Aragala API methods (V1 Self-Contained)
export const aragalaAPI = {
  /**
   * Analyze chart for Aragala (Jaimini Interventions)
   * V1 API: Accepts birth_data only (self-contained)
   * @param birthData Birth data with complete birth details
   * @param chartId Optional chart ID
   * @returns Aragala analysis with house-wise interventions
   */
  async analyze(birthData: {
    name: string;
    birth_datetime: string;
    latitude: number;
    longitude: number;
    location_name: string;
    timezone: string;
    ayanamsa?: string;
    house_system?: string;
  }, chartId?: string): Promise<any> {
    const response = await api.post('/aragala/analyze', {
      birth_data: {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        location_name: birthData.location_name,
        timezone: birthData.timezone,
        ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
        house_system: birthData.house_system || 'W',
      },
      chart_id: chartId,
    });
    return response.data;
  },

  /**
   * Get Aragala reference information
   * @returns Complete reference with rules and calculations
   */
  async getReference(): Promise<any> {
    const response = await api.get('/aragala/reference');
    return response.data;
  },
};

// Mrityu Bhaga API methods (V1 Self-Contained)
export const mrityuBhagaAPI = {
  /**
   * Analyze chart for Mrityu Bhaga (Degree of Death)
   * V1 API: Accepts birth_data only (self-contained)
   * @param birthData Birth data with complete birth details
   * @param orb Orb in degrees (0.5-3.0, default 1.0)
   * @param chartId Optional chart ID
   * @returns Mrityu Bhaga analysis with affected planets
   */
  async analyze(birthData: {
    name: string;
    birth_datetime: string;
    latitude: number;
    longitude: number;
    location_name: string;
    timezone: string;
    ayanamsa?: string;
    house_system?: string;
  }, orb: number = 1.0, chartId?: string): Promise<any> {
    const response = await api.post('/mrityu-bhaga/analyze', {
      birth_data: {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        location_name: birthData.location_name,
        timezone: birthData.timezone,
        ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
        house_system: birthData.house_system || 'W',
      },
      orb: orb,
      chart_id: chartId,
    });
    return response.data;
  },

  /**
   * Get Mrityu Bhaga reference table
   * @returns Traditional degrees for all signs
   */
  async getReference(): Promise<any> {
    const response = await api.get('/mrityu-bhaga/reference');
    return response.data;
  },

  /**
   * Check if a specific degree is on Mrityu Bhaga
   * @param longitude Planet longitude (0-360)
   * @param planetName Planet name
   * @param orb Orb in degrees
   * @returns Quick check result
   */
  async checkDegree(longitude: number, planetName: string, orb: number = 1.0): Promise<any> {
    const response = await api.get('/mrityu-bhaga/check-degree', {
      params: {
        longitude: longitude,
        planet_name: planetName,
        orb: orb,
      },
    });
    return response.data;
  },
};

// Dagdha Lagna API methods
export const dagdhaLagnaAPI = {
  /**
   * Check if a time has Dagdha Lagna (burnt ascendant)
   * @param dateTimeStr ISO format datetime
   * @param latitude Location latitude
   * @param longitude Location longitude
   * @param locationName Location name
   * @returns Dagdha Lagna analysis with Moon cancellation check
   */
  async checkMuhurta(dateTimeStr: string, latitude: number, longitude: number, locationName: string): Promise<any> {
    const response = await api.post('/dagdha-lagna/check-muhurta', null, {
      params: {
        datetime_str: dateTimeStr,
        latitude: latitude,
        longitude: longitude,
        location_name: locationName,
      },
    });
    return response.data;
  },

  /**
   * Get today's Dagdha status
   * @param latitude Location latitude
   * @param longitude Location longitude
   * @returns Today's Dagdha sign and safe signs
   */
  async getTodayStatus(latitude: number, longitude: number): Promise<any> {
    const response = await api.get('/dagdha-lagna/today-status', {
      params: {
        latitude: latitude,
        longitude: longitude,
      },
    });
    return response.data;
  },

  /**
   * Get Dagdha Lagna reference table
   * @returns Complete reference with all weekday combinations
   */
  async getReference(): Promise<any> {
    const response = await api.get('/dagdha-lagna/reference');
    return response.data;
  },

  /**
   * Find safe (non-Dagdha) times on a given date
   * @param date Date to scan (YYYY-MM-DD)
   * @param latitude Location latitude
   * @param longitude Location longitude
   * @param locationName Location name
   * @param startHour Starting hour (0-23)
   * @param durationHours Hours to scan
   * @returns List of safe time windows
   */
  async findSafeTimes(
    date: string,
    latitude: number,
    longitude: number,
    locationName: string,
    startHour: number = 6,
    durationHours: number = 12
  ): Promise<any> {
    const response = await api.get('/dagdha-lagna/find-favorable', {
      params: {
        datetime_str: `${date}T${String(startHour).padStart(2, '0')}:00:00`,
        latitude: latitude,
        longitude: longitude,
        hours_to_search: durationHours,
      },
    });
    return response.data;
  },
};

// Marriage Analysis API methods
export const marriageAnalysisAPI = {
  /**
   * Generate comprehensive marriage prediction analysis
   * @param birthData Birth data including name, datetime, location, timezone
   * @returns Complete marriage analysis with confidence scoring, dosha, sensitivity, and timing windows
   */
  async analyze(birthData: {
    name: string;
    birth_datetime: string;
    latitude: number;
    longitude: number;
    location_name: string;
    timezone: string;
    ayanamsa?: string;
    include_timing_windows?: boolean;
    timing_years_ahead?: number;
  }): Promise<any> {
    const response = await api.post('/marriage-analysis/analyze', birthData);
    return response.data;
  },

  /**
   * Health check for marriage analysis service
   * @returns Service status and feature list
   */
  async healthCheck(): Promise<any> {
    const response = await api.get('/marriage-analysis/health');
    return response.data;
  },
};

export default api;
