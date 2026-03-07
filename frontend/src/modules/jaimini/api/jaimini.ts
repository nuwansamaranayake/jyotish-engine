import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';
import type { ArudhaResponse, ArudhaReference } from '../types/arudha';

export const jaiminiAPI = {
  async calculate(birthData: BirthData) {
    const response = await apiClient.post('/jaimini/analyze', {
      birth_data: birthData
    });
    return response.data;
  },

  /**
   * Calculate all 12 Arudha Padas
   */
  async calculateArudhaPadas(birthData: BirthData): Promise<ArudhaResponse> {
    const response = await apiClient.post('/jaimini/arudha-padas', {
      birth_data: birthData
    });
    return response.data;
  },

  /**
   * Get Arudha Pada reference information
   */
  async getArudhaReference(): Promise<ArudhaReference> {
    const response = await apiClient.get('/jaimini/arudha-padas/reference');
    return response.data;
  }
};
