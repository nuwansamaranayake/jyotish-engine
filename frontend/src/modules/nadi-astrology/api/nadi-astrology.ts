import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const nadiAstrologyAPI = {
  async calculate(birthData: BirthData) {
    // Nadi expects flat fields (no nested birth_data)
    const response = await apiClient.post('/nadi/analyze', {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      division: 150,
      include_dominant_themes: true,
      top_themes_count: 5,
    });
    return response.data;
  }
};
