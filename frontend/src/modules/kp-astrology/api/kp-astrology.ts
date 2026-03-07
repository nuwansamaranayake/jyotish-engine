import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const kpAstrologyAPI = {
  async calculate(birthData: BirthData) {
    // KP expects flat fields with 'ayanamsa' (uppercase, not 'ayanamsa_type')
    const response = await apiClient.post('/kp/analyze', {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      ayanamsa: (birthData.ayanamsa_type || 'KRISHNAMURTI').toUpperCase(),
    });
    return response.data;
  }
};
