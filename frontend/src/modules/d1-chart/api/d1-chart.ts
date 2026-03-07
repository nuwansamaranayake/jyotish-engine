import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const d1ChartAPI = {
  async calculate(birthData: BirthData) {
    const response = await apiClient.post('/charts/generate', {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      timezone: birthData.timezone,
      location_name: birthData.location_name,
      ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
    });
    
    const data = response.data;
    
    // Transform planetary_positions object to planets array
    const planets = Object.entries(data.planetary_positions).map(([name, position]: [string, any]) => ({
      planet: name,
      longitude: position.longitude,
      longitude_in_rashi: position.longitude_in_rashi,
      sign: position.rashi.rashi_name,
      house: position.house,
      nakshatra: position.nakshatra,
      is_retrograde: position.is_retrograde,
      dignity: position.dignity
    }));
    
    return {
      ascendant: data.ascendant,
      ascendant_sign: data.planetary_positions.Ascendant?.rashi?.rashi_name || '',
      planets
    };
  }
};
