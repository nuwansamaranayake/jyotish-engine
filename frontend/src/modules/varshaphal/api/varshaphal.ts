import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const varshaphalAPI = {
  async calculate(birthData: BirthData) {
    // Varshaphal expects flat fields (not nested birth_data)
    const response = await apiClient.post('/varshaphal/calculate', {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      return_year: birthData.varshaphal_year || new Date().getFullYear(),
    });
    return response.data;
  }
};
