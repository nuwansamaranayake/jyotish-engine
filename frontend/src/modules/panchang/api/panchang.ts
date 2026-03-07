import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const panchangAPI = {
  async calculate(birthData: BirthData) {
    // Get current date and time for Panchang calculation
    const now = new Date();
    const calculationDate = now.toISOString();
    
    const response = await apiClient.post('/panchang/calculate', {
      birth_data: {
        name: birthData.name,
        birth_datetime: birthData.birth_datetime,
        latitude: birthData.latitude,
        longitude: birthData.longitude,
        timezone: birthData.timezone,
        location_name: birthData.location_name,
        ayanamsa_type: birthData.ayanamsa || 'LAHIRI',
      },
      calculation_date: calculationDate,
      include_moon_timings: true,
      include_rahukala: true,
      include_yamaghanta: true,
      include_muhurta: true
    });
    
    return response.data;
  }
};
