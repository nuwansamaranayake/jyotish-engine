import api from '@/services/api';
import type { BirthData } from '@/shared/types';

export interface KarakamshaLagna {
  sign_number: number;
  sign_name: string;
  longitude: number;
}

export interface AtmakarakaInfo {
  planet: string;
  longitude: number;
  degree_in_sign: number;
  rashi: string;
  nakshatra: string;
}

export interface CharakarakaInfo {
  planet: string;
  degree_in_sign: number;
  longitude: number;
}

export interface PlanetPosition {
  planet: string;
  original_d1_longitude: number;
  original_d1_rashi: string;
  d9_longitude: number;
  d9_rashi_number: number;
  d9_rashi_name: string;
  d9_degrees_in_rashi: number;
  house_from_karakamsha: number;
  is_retrograde: boolean;
}

export interface KarakamshaChart {
  chart_name: string;
  full_name: string;
  description: string;
  division: string;
  karakamsha_lagna: KarakamshaLagna;
  atmakaraka: AtmakarakaInfo;
  charakarakas: Record<string, CharakarakaInfo>;
  planetary_positions: Record<string, PlanetPosition>;
}

export const karakamshaAPI = {
  /**
   * Calculate Karakamsha chart from birth data
   */
  async calculate(birthData: BirthData): Promise<KarakamshaChart> {
    const response = await api.post('/karakamsha/calculate', birthData);
    return response.data;
  },

  /**
   * Get reference information about Karakamsha and Charakarakas
   */
  async getReference(): Promise<any> {
    const response = await api.get('/karakamsha/reference');
    return response.data;
  },
};
