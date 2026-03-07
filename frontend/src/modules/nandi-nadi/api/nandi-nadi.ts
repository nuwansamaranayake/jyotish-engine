import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const nandiNadiAPI = {
  async calculate(birthData: BirthData) {
    const response = await apiClient.post('/nandi-nadi/analyze', {
      birth_data: birthData
    });
    return response.data;
  }
};
