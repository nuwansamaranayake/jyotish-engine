import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';

export const dashasAPI = {
  async calculate(birthData: BirthData, system: string = 'vimshottari') {
    // Use proper dashas endpoints: /dashas/vimshottari/calculate, /dashas/yogini/calculate, /dashas/chara/calculate
    const response = await apiClient.post(`/dashas/${system}/calculate`, {
      birth_data: birthData,
    });
    return response.data;
  }
};
