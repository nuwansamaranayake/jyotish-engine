/**
 * Panchang API Response Types
 * 
 * These interfaces match the exact structure returned by the backend API:
 * POST /api/v1/panchang/calculate
 */

export interface TithiData {
  number: number;
  name: string;
  paksha: 'Shukla' | 'Krishna';
  paksha_english: 'Bright' | 'Dark';
  lord: string;
  deity: string;
  balance_percentage: number;
  quality: string;
  description: string;
}

export interface NakshatraData {
  number: number;
  name: string;
  pada: number;
  lord: string;
  deity: string;
  symbol: string;
  gana: 'Deva' | 'Manushya' | 'Rakshasa';
  quality: string;
  description: string;
}

export interface YogaData {
  number: number;
  name: string;
  description: string;
}

export interface KaranaData {
  name: string;
  description: string;
}

export interface VaraData {
  sanskrit: string;
  english: string;
  lord: string;
}

export interface SunTimings {
  sunrise: string;
  sunset: string;
  day_duration_hours: number;
}

export interface MoonTimings {
  moonrise: string;
  moonset: string;
  moon_duration_hours?: number;
}

export interface InauspiciousPeriod {
  start: string;
  end: string;
  duration_minutes: number;
}

export interface RahuKalaData extends InauspiciousPeriod {
  weekday: string;
}

export interface GulikaData extends InauspiciousPeriod {
  also_known_as: string;
}

export interface YamaghantaData extends InauspiciousPeriod {
  severity: string;
}

export interface AuspiciousInfo {
  overall_quality: string;
  tithi_quality: string;
  nakshatra_quality: string;
  yoga_quality: string;
  favorable_activities: string[];
  unfavorable_activities: string[];
}

export interface PanchangMetadata {
  api_version: string;
  module: string;
  calculation_date: string;
  location: string;
  ayanamsa: {
    type: string;
    value: number;
    description: string;
  };
}

export interface PanchangResponse {
  success: boolean;
  tithi: TithiData;
  nakshatra: NakshatraData;
  yoga: YogaData;
  karana: KaranaData;
  vara: VaraData;
  paksha: 'Shukla' | 'Krishna';
  sunrise: string;
  sunset: string;
  sun_timings: SunTimings;
  moon_timings?: MoonTimings;
  gana: string;
  rahukala?: RahuKalaData;
  gulikakala?: GulikaData;
  yamaghanta?: YamaghantaData;
  auspicious_info: AuspiciousInfo;
  metadata: PanchangMetadata;
}

/**
 * Request payload for panchang calculation
 */
export interface PanchangRequest {
  birth_data: {
    name: string;
    birth_datetime: string;
    latitude: number;
    longitude: number;
    location_name: string;
    timezone: string;
    ayanamsa_type?: string;
  };
  calculation_date?: string;
  include_muhurta?: boolean;
  include_rahukala?: boolean;
  include_yamaghanta?: boolean;
  include_moon_timings?: boolean;
}
