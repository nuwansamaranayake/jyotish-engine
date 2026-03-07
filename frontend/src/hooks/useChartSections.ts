/**
 * useChartSections Hook
 * 
 * Custom hook for managing state of all chart sections.
 * Each section has independent loading/error/data states.
 * Supports parallel API calls with error isolation.
 */

import { useState, useCallback } from 'react';
import type { ChartSections, AsyncData } from '../types/api-responses';
import {
  chartAPI,
  dashaAPI,
  divisionalAPI,
  yogasAPI,
  ashtakavargaAPI,
  transitsAPI,
  eventsAPI,
  kpAPI,
  nadiAPI,
  bhavaAPI,
  mrityuBhagaAPI,
  aragalaAPI,
  dagdhaLagnaAPI,
  varshaphalAPI,
  matchingAPI,
} from '../services/api';

// Initial state for AsyncData
const createInitialAsyncData = <T,>(): AsyncData<T> => ({
  loading: false,
  data: null,
  error: null,
});

// Initial state for all sections
const createInitialSections = (): ChartSections => ({
  basicChart: createInitialAsyncData(),
  divisionalCharts: createInitialAsyncData(),
  vimshottariDasha: createInitialAsyncData(),
  yoginiDasha: createInitialAsyncData(),
  charaDasha: createInitialAsyncData(),
  ashtakavarga: createInitialAsyncData(),
  yogas: createInitialAsyncData(),
  transits: createInitialAsyncData(),
  futureTransits: createInitialAsyncData(),
  events: createInitialAsyncData(),
  kp: createInitialAsyncData(),
  nadiAnalyze: createInitialAsyncData(),
  nadiBindu: createInitialAsyncData(),
  nadiKaraka: createInitialAsyncData(),
  nadiLongevity: createInitialAsyncData(),
  nadiRemedies: createInitialAsyncData(),
  nadiTiming: createInitialAsyncData(),
  nadiReference: createInitialAsyncData(),
  bhava: createInitialAsyncData(),
  mrityu: createInitialAsyncData(),
  aragala: createInitialAsyncData(),
  dagdha: createInitialAsyncData(),
  varshaphal: createInitialAsyncData(),
  matching: createInitialAsyncData(),
});

export interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

export const useChartSections = () => {
  const [sections, setSections] = useState<ChartSections>(createInitialSections());

  /**
   * Update a specific section's state
   */
  const updateSection = useCallback(<K extends keyof ChartSections>(
    sectionKey: K,
    updates: Partial<ChartSections[K]>
  ) => {
    setSections(prev => ({
      ...prev,
      [sectionKey]: {
        ...prev[sectionKey],
        ...updates,
      },
    }));
  }, []);

  /**
   * Set loading state for a section
   */
  const setLoading = useCallback((sectionKey: keyof ChartSections, loading: boolean) => {
    updateSection(sectionKey, { loading } as any);
  }, [updateSection]);

  /**
   * Set data for a section
   */
  const setData = useCallback(<K extends keyof ChartSections>(
    sectionKey: K,
    data: ChartSections[K]['data']
  ) => {
    updateSection(sectionKey, { data, loading: false, error: null } as any);
  }, [updateSection]);

  /**
   * Set error for a section
   */
  const setError = useCallback((sectionKey: keyof ChartSections, error: string) => {
    updateSection(sectionKey, { error, loading: false } as any);
  }, [updateSection]);

  /**
   * Reset all sections to initial state
   */
  const reset = useCallback(() => {
    setSections(createInitialSections());
  }, []);

  /**
   * Generate all chart sections by calling individual APIs in parallel
   */
  const generateAll = useCallback(async (birthData: BirthData) => {
    // Reset all sections first
    reset();

    // Parse birth data for specific API needs
    const birthDatetime = new Date(birthData.birth_datetime);
    const birthDate = birthDatetime.toISOString().split('T')[0];
    const birthTime = birthDatetime.toTimeString().slice(0, 5);

    // Current date for transits
    const now = new Date();
    const currentDate = now.toISOString().split('T')[0];
    
    // 6 months ahead for future transits
    const sixMonthsLater = new Date(now.getTime() + 180 * 24 * 60 * 60 * 1000);
    const futureDate = sixMonthsLater.toISOString().split('T')[0];

    // Current year for Varshaphal
    const currentYear = now.getFullYear();

    // API request data structures for backend V2 APIs
    // Most APIs expect BirthDataRequest format with ISO datetime
    const chartRequest = {
      name: birthData.name || 'Chart',
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      ayanamsa_type: birthData.ayanamsa_type || 'Lahiri',
    };

    // Define all API calls with their section keys
    const apiCalls: Array<{
      key: keyof ChartSections;
      promise: Promise<any>;
    }> = [
      {
        key: 'basicChart',
        promise: chartAPI.generateChart(chartRequest),
      },
      {
        key: 'divisionalCharts',
        promise: (async () => {
          // First get basic chart for planetary positions
          const basic = await chartAPI.generateChart(chartRequest);
          return divisionalAPI.calculate(basic.planets);
        })(),
      },
      {
        key: 'yogas',
        promise: yogasAPI.detectAll(chartRequest),
      },
      {
        key: 'ashtakavarga',
        promise: ashtakavargaAPI.calculate(chartRequest),
      },
      {
        key: 'transits',
        promise: transitsAPI.getCurrentTransits(
          birthData.birth_datetime.split('T')[0],
          birthTime,
          birthData.latitude,
          birthData.longitude,
          birthData.timezone,
          currentDate,
          now.toTimeString().slice(0, 5)
        ),
      },
      {
        key: 'futureTransits',
        promise: transitsAPI.getFutureTransits(
          chartRequest,
          currentDate,
          futureDate
        ),
      },
      {
        key: 'events',
        promise: eventsAPI.predictEvents(chartRequest),
      },
      {
        key: 'kp',
        promise: kpAPI.calculate(chartRequest),
      },
      {
        key: 'nadiAnalyze',
        promise: nadiAPI.analyze(chartRequest),
      },
      {
        key: 'nadiBindu',
        promise: nadiAPI.binduSadhana(chartRequest),
      },
      {
        key: 'nadiKaraka',
        promise: nadiAPI.karakaAnalysis(chartRequest),
      },
      {
        key: 'nadiLongevity',
        promise: nadiAPI.longevity(chartRequest),
      },
      {
        key: 'nadiRemedies',
        promise: nadiAPI.remedies(chartRequest),
      },
      {
        key: 'nadiTiming',
        promise: nadiAPI.timing(chartRequest),
      },
      {
        key: 'nadiReference',
        promise: nadiAPI.reference(),
      },
      {
        key: 'aragala',
        promise: aragalaAPI.analyze(chartRequest),
      },
      {
        key: 'dagdha',
        promise: dagdhaLagnaAPI.checkMuhurta(
          birthData.birth_datetime,
          birthData.latitude,
          birthData.longitude,
          birthData.location_name
        ),
      },
      {
        key: 'varshaphal',
        promise: varshaphalAPI.calculate(chartRequest, currentYear),
      },
    ];

    // Dasha APIs need Moon longitude from basic chart
    // We'll fetch these after basic chart is available
    const basicChartResult = await chartAPI.generateChart(chartRequest).catch(err => null);
    
    if (basicChartResult) {
      setData('basicChart', basicChartResult);
      
      // Extract Moon longitude
      const moonPlanet = basicChartResult.planets?.find((p: any) => p.planet === 'Moon');
      const moonLongitude = moonPlanet?.longitude || 0;

      // Add dasha API calls
      apiCalls.push(
        {
          key: 'vimshottariDasha',
          promise: dashaAPI.calculate(moonLongitude, birthData.birth_datetime),
        }
        // TODO: Add Yogini and Chara dasha when endpoints are ready
      );

      // Add Bhava and Mrityu which need chart data
      const ascendantDegree = basicChartResult.ascendant?.longitude || 0;
      const planets = basicChartResult.planets || [];

      apiCalls.push(
        {
          key: 'bhava',
          promise: bhavaAPI.calculate(ascendantDegree, planets),
        },
        {
          key: 'mrityu',
          promise: mrityuBhagaAPI.analyze(planets),
        }
      );
    }

    // Set all sections to loading
    apiCalls.forEach(({ key }) => setLoading(key, true));

    // Execute all API calls in parallel
    const results = await Promise.allSettled(
      apiCalls.map(({ promise }) => promise)
    );

    // Process results
    results.forEach((result, index) => {
      const { key } = apiCalls[index];
      
      if (result.status === 'fulfilled') {
        setData(key, result.value);
        console.log(`✅ ${key}: Success`);
      } else {
        const errorMessage = result.reason?.userMessage 
          || result.reason?.message 
          || 'Failed to load data';
        setError(key, errorMessage);
        console.error(`❌ ${key}: ${errorMessage}`);
      }
    });

    console.log(`📊 Chart generation complete. ${results.filter(r => r.status === 'fulfilled').length}/${results.length} APIs succeeded.`);
  }, [reset, setLoading, setData, setError]);

  /**
   * Retry a specific section
   */
  const retrySection = useCallback(async (
    sectionKey: keyof ChartSections,
    birthData: BirthData
  ) => {
    setLoading(sectionKey, true);

    try {
      // Build request for retry
      const chartRequest = {
        name: birthData.name || 'Chart',
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        location_name: birthData.location_name,
        timezone: birthData.timezone,
        ayanamsa_type: birthData.ayanamsa_type || 'Lahiri',
      };

      let result;

      // Call appropriate API based on section
      switch (sectionKey) {
        case 'basicChart':
          result = await chartAPI.generateChart(chartRequest);
          break;
        case 'yogas':
          result = await yogasAPI.detectAll(chartRequest);
          break;
        case 'ashtakavarga':
          result = await ashtakavargaAPI.calculate(chartRequest);
          break;
        case 'kp':
          result = await kpAPI.calculate(chartRequest);
          break;
        case 'nadiAnalyze':
          result = await nadiAPI.analyze(chartRequest);
          break;
        case 'nadiBindu':
          result = await nadiAPI.binduSadhana(chartRequest);
          break;
        case 'nadiKaraka':
          result = await nadiAPI.karakaAnalysis(chartRequest);
          break;
        case 'nadiLongevity':
          result = await nadiAPI.longevity(chartRequest);
          break;
        case 'nadiRemedies':
          result = await nadiAPI.remedies(chartRequest);
          break;
        case 'nadiTiming':
          result = await nadiAPI.timing(chartRequest);
          break;
        case 'nadiReference':
          result = await nadiAPI.reference();
          break;
        case 'aragala':
          result = await aragalaAPI.analyze(chartRequest);
          break;
        case 'varshaphal':
          result = await varshaphalAPI.calculate(chartRequest, new Date().getFullYear());
          break;
        default:
          throw new Error(`Retry not implemented for section: ${sectionKey}`);
      }

      setData(sectionKey, result);
      console.log(`✅ Retry ${sectionKey}: Success`);
    } catch (error: any) {
      const errorMessage = error?.userMessage || error?.message || 'Retry failed';
      setError(sectionKey, errorMessage);
      console.error(`❌ Retry ${sectionKey}: ${errorMessage}`);
    }
  }, [setLoading, setData, setError]);

  return {
    sections,
    generateAll,
    retrySection,
    reset,
    updateSection,
    setLoading,
    setData,
    setError,
  };
};
