/**
 * Format Adapter - Normalizes v1 and v2.1 API responses to UI format
 * 
 * This adapter ensures the UI always receives data in the expected v1 structure,
 * regardless of whether the backend returns v1 or v2.1 format.
 */

interface V21Chart {
  chart_id: string;
  type: string;
  bodies: { [key: string]: any };
  ascendant_data?: {
    sign: string;
    longitude: number;
    longitude_in_sign: number;
    nakshatra: { name: string; pada: number };
  };
}

interface V1Chart {
  type: string;
  description: string;
  planets: any[];
  houses: any[];
  ascendant: number;
  ascendant_sign: string;
}

/**
 * Detect if response is v2.1 format
 */
export function isV21Format(data: any): boolean {
  return (
    data?.meta?.schema_version === '2.1' ||
    (data?.primary && Array.isArray(data?.charts))
  );
}

/**
 * Convert v2.1 chart array to v1 chart object structure
 */
function convertV21ChartToV1(v21Chart: V21Chart): V1Chart {
  // Convert bodies back to planets array, adding Ascendant if ascendant_data exists
  const planets: any[] = [];
  
  // Add Ascendant first if it exists
  if (v21Chart.ascendant_data) {
    planets.push({
      planet: 'Ascendant',
      name: 'Ascendant',
      longitude: v21Chart.ascendant_data.longitude,
      longitude_in_rashi: v21Chart.ascendant_data.longitude_in_sign,
      sign: v21Chart.ascendant_data.sign,
      sign_name: v21Chart.ascendant_data.sign,
      house: 1, // Ascendant is always in house 1
      nakshatra: {
        name: v21Chart.ascendant_data.nakshatra.name,
        pada: v21Chart.ascendant_data.nakshatra.pada,
        number: 0 // Will be set correctly by backend
      },
      is_retrograde: false,
      dignity: 'N/A'
    });
  }
  
  // Add planets from bodies
  if (v21Chart.bodies) {
    Object.values(v21Chart.bodies).forEach((body: any) => {
      planets.push({
        planet: body.body_id,
        name: body.body_id,
        longitude: body.longitude,
        longitude_in_rashi: body.longitude_in_sign,
        sign: body.sign_name,
        sign_name: body.sign_name,
        house: body.house,
        nakshatra: body.nakshatra,
        is_retrograde: body.is_retrograde,
        dignity: body.dignity
      });
    });
  }
  
  return {
    type: v21Chart.type,
    description: getChartDescription(v21Chart.type),
    planets: planets,
    houses: [], // Houses structure unchanged in v2.1
    ascendant: v21Chart.ascendant_data?.longitude || 0,
    ascendant_sign: v21Chart.ascendant_data?.sign || 'Unknown'
  };
}

/**
 * Get chart description from chart type
 */
function getChartDescription(type: string): string {
  const descriptions: { [key: string]: string } = {
    'D1': 'Main birth chart - overall life themes, personality, health',
    'D3': 'Drekkana - Siblings, courage, early efforts',
    'D9': 'Navamsa - Marriage, spouse, spirituality, dharma',
    'D10': 'Dasamsa - Career, profession, status, authority',
    'D7': 'Saptamsa - Children, creativity, progeny',
    'D12': 'Dwadasamsa - Parents, ancestry, past life karma',
    'D16': 'Shodasamsa - Vehicles, conveyances, comforts',
    'D20': 'Vimshamsa - Spiritual development, worship',
    'D24': 'Chaturvimshamsa - Education, learning',
    'D27': 'Nakshatramsa - Strengths, weaknesses',
    'D60': 'Shashtiamsa - Master chart, past life karma'
  };
  return descriptions[type] || `${type} divisional chart`;
}

/**
 * Normalize v2.1 format to v1 structure for UI compatibility
 */
export function normalizeToV1Format(data: any): any {
  if (!isV21Format(data)) {
    // Already v1 format, return as-is
    return data;
  }
  
  console.log('🔄 Detected v2.1 format, converting to v1 for UI...');
  
  // Convert v2.1 charts array to v1 charts object
  const charts: any = {};
  
  if (Array.isArray(data.charts)) {
    data.charts.forEach((chart: V21Chart) => {
      const chartKey = chartIdToKey(chart.chart_id);
      charts[chartKey] = convertV21ChartToV1(chart);
    });
  }
  
  // Use legacy.raw_engine_output if available (contains full v1 structure)
  if (data.legacy?.raw_engine_output) {
    console.log('✅ Using legacy.raw_engine_output for full v1 compatibility');
    return data.legacy.raw_engine_output;
  }
  
  // Otherwise, construct v1-like structure
  return {
    metadata: data.meta ? {
      name: data.meta.name || 'Unknown',
      birth: data.meta.birth || {},
      calculated_on: data.meta.generated_at,
      ayanamsha: data.meta.ayanamsa,
      software: `${data.meta.engine} v${data.meta.engine_version}`
    } : {},
    charts: charts,
    panchanga: data.timing?.panchanga || {},
    shadbala: data.shadbala || {},
    ashtakavarga: data.ashtakavarga || {},
    dasha: data.timing?.dasha || data.dasha || {},
    yogas: data.yogas || [],
    transits: data.transits || [],
    event_triggers: data.event_triggers || [],
    kp_astrology: data.kp_astrology,
    nadi_astrology: data.nadi_astrology,
    varshaphal: data.varshaphal,
    bhava_chart: data.bhava_chart,
    mrityu_bhaga: data.mrityu_bhaga,
    aragala: data.aragala,
    brigu_utilities: data.brigu_utilities,
    marriage_analysis: data.marriage_analysis,
    venus_mars_approach: data.venus_mars_approach,
    nandi_nadi: data.nandi_nadi,
    d10_career_analysis: data.d10_career_analysis,
    d3_wealth_analysis: data.d3_wealth_analysis,
    ai_guidance: []
  };
}

/**
 * Convert chart_id to v1 chart key
 */
function chartIdToKey(chartId: string): string {
  const mapping: { [key: string]: string } = {
    'D1': 'd1_lagna',
    'D3': 'd3_drekkana',
    'D9': 'd9_navamsa',
    'D10': 'd10_dasamsa',
    'D7': 'd7_saptamsa',
    'D12': 'd12_dwadasamsa',
    'D16': 'd16_shodasamsa',
    'D20': 'd20_vimshamsa',
    'D24': 'd24_chaturvimshamsa',
    'D27': 'd27_nakshatramsa',
    'D60': 'd60_shashtiamsa'
  };
  return mapping[chartId] || chartId.toLowerCase();
}
