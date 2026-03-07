export interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
  house_system?: string;
  include_dasha_systems?: string[]; // Optional: ['vimshottari', 'yogini', 'chara']. Default: all 3
  include_charts?: string[]; // NEW: Optional: ['D1', 'D9', 'D10']. Default: all 12 charts
}

export interface LocationResult {
  name: string;
  latitude: number;
  longitude: number;
  timezone: string;
  country: string;
}

export interface BirthDataFormValues {
  name: string;
  birth_date: string;
  birth_time: string;
  location_name: string;
  latitude: number;
  longitude: number;
  timezone: string;
  ayanamsa_type: 'LAHIRI' | 'RAMAN' | 'KRISHNAMURTI' | 'YUKTESHWAR';
  house_system: 'W' | 'E' | 'P';
}
