export interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  timezone: string;
  location_name: string;
  ayanamsa_type?: string;  // Backend expects ayanamsa_type, not ayanamsa
  house_system?: string;
  varshaphal_year?: number;
}

export interface Profile extends BirthData {
  id: string;
  created_at: string;
  updated_at: string;
}
