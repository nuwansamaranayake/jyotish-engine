/**
 * TypeScript Type Definitions for Vedic Astrology Charts
 * 
 * Defines interfaces for birth data, planetary positions, houses, and chart responses.
 */

export type BirthData = {
  name: string;
  birth_datetime: string; // ISO 8601 format
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
  house_system?: string;
};

export type RashiInfo = {
  rashi_number: number; // 1-12
  rashi_name: string;
  rashi_lord: string;
  degrees_in_rashi: number;
};

// NEW: Aligned with backend v1.0 spec
export type NakshatraInfo = {
  number: number; // 1-27
  name: string;
  pada: number; // 1-4
  lord?: string; // Optional for backward compatibility
  degrees_in_nakshatra?: number; // Optional for backward compatibility
};

// NEW: Aligned with backend v1.0 spec
export type PlanetPosition = {
  // NEW PRIMARY FIELDS (v1.0)
  name: string; // New standard field
  sign_name: string; // New standard field
  sign_index: number; // New field (1-12)
  
  // DEPRECATED (kept for backward compatibility)
  planet: string; // Use 'name' instead
  sign?: string; // Use 'sign_name' instead
  
  // STANDARD FIELDS
  longitude: number;
  longitude_in_rashi: number; // Degree within the sign (0-30)
  house: number; // House number 1-12
  nakshatra: NakshatraInfo; // Now a structured object
  is_retrograde: boolean;
  dignity: string; // 'Exalted', 'Debilitated', 'Own Sign', 'Moolatrikona', 'Natural'
  
  // OPTIONAL (may not be in all responses)
  latitude?: number;
  speed?: number;
  rashi?: RashiInfo; // Old format
  is_combusted?: boolean;
};

export type HouseData = {
  cusps: number[]; // 12 house cusps in degrees
  system: string; // 'W', 'E', 'P', etc.
  ascendant: number;
  mc: number; // Midheaven
  house_lords: { [houseNumber: number]: string };
  planets_in_houses: { [houseNumber: number]: string[] };
};

export type ChartResponse = {
  chart_id: string;
  birth_data: BirthData;
  planetary_positions: { [planetName: string]: PlanetPosition };
  houses: HouseData;
  ascendant: number;
  mc: number;
  calculated_at: string;
};

// API Request type for chart generation
export type ChartGenerationRequest = {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
  house_system?: string;
};

// Utility types for UI
export type PlanetSymbol = {
  name: string;
  symbol: string;
  color: string;
};

export const PLANET_SYMBOLS: { [key: string]: PlanetSymbol } = {
  Sun: { name: 'Sun', symbol: '☉', color: '#FFA500' },
  Moon: { name: 'Moon', symbol: '☽', color: '#C0C0C0' },
  Mars: { name: 'Mars', symbol: '♂', color: '#DC143C' },
  Mercury: { name: 'Mercury', symbol: '☿', color: '#32CD32' },
  Jupiter: { name: 'Jupiter', symbol: '♃', color: '#FFD700' },
  Venus: { name: 'Venus', symbol: '♀', color: '#FF69B4' },
  Saturn: { name: 'Saturn', symbol: '♄', color: '#4B0082' },
  Rahu: { name: 'Rahu', symbol: '☊', color: '#8B4513' },
  Ketu: { name: 'Ketu', symbol: '☋', color: '#8B4513' },
  Ascendant: { name: 'Ascendant', symbol: '⬆', color: '#4B5563' },
};

export const RASHI_NAMES = [
  'Aries', 'Taurus', 'Gemini', 'Cancer',
  'Leo', 'Virgo', 'Libra', 'Scorpio',
  'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
];

export const RASHI_SYMBOLS: { [key: string]: string } = {
  Aries: '♈',
  Taurus: '♉',
  Gemini: '♊',
  Cancer: '♋',
  Leo: '♌',
  Virgo: '♍',
  Libra: '♎',
  Scorpio: '♏',
  Sagittarius: '♐',
  Capricorn: '♑',
  Aquarius: '♒',
  Pisces: '♓',
};
