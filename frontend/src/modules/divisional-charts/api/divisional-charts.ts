import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const divisionalChartsAPI = {
  async calculate(birthData: BirthData, division: number = 9) {
    const response = await apiClient.post('/divisional/calculate', {
      birth_data: {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        timezone: birthData.timezone,
        location_name: birthData.location_name,
        ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
      },
      charts: division ? [`D${division}`] : undefined
    });
    
    const data = response.data;
    const chartKey = `D${division}`;
    const chart = data.divisional_charts?.[chartKey];
    
    if (!chart) {
      throw new Error(`Chart ${chartKey} not found in response`);
    }
    
    // Transform planetary_positions object to planets array
    const planets = Object.entries(chart.planetary_positions).map(([name, position]: [string, any]) => ({
      planet: name,
      longitude: position.longitude,
      longitude_in_rashi: position.longitude_in_rashi,
      sign: position.rashi.rashi_name,
      house: position.house,
      nakshatra: position.nakshatra,
      is_retrograde: position.is_retrograde,
      dignity: position.dignity
    }));
    
    // Prefer explicit lagna block if present; fallback to Ascendant planet
    const lagna = chart.lagna || chart.planetary_positions.Ascendant || {};

    return {
      ascendant: lagna.longitude || lagna.longitude_in_rashi || 0,
      ascendant_sign: lagna.rashi_name || lagna.rashi?.rashi_name || '',
      lagna,
      planets
    };
  }
};
