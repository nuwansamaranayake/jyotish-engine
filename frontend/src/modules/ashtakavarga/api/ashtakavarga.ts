import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const ashtakavargaAPI = {
  async calculate(birthData: BirthData) {
    const response = await apiClient.post('/ashtakavarga/calculate', {
      birth_data: birthData
    });
    return response.data;
  }
};
