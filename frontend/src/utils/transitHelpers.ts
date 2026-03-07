/**
 * Transit Helper Utilities
 * 
 * Provides backward-compatible accessor functions for transit planet data
 * that work with both old and new API schema versions.
 */

/**
 * Transit Planet Position interface (supports both old and new schemas)
 * Can be used as a type for backward-compatible transit data
 */
export interface TransitPlanetData {
  // NEW fields (if backend is updated)
  name?: string;
  sign_name?: string;
  sign_index?: number;
  
  // OLD/CURRENT fields (deprecated but supported)
  planet?: string;
  sign?: string;
  
  // Common fields
  longitude: number;
  degrees_in_sign: number;
  nakshatra: string | { name: string; number?: number; pada?: number };
  pada?: number;
  house_from_natal_ascendant: number;
  is_retrograde: boolean;
  speed: number;
}

/**
 * Get planet name from transit data (backward compatible)
 * Works with both 'name' (new) and 'planet' (old) fields
 */
export const getTransitPlanetName = (planet: TransitPlanetData): string => {
  return planet.name || planet.planet || 'Unknown';
};

/**
 * Get sign name from transit data (backward compatible)
 * Works with both 'sign_name' (new) and 'sign' (old) fields
 */
export const getTransitSignName = (planet: TransitPlanetData): string => {
  return planet.sign_name || planet.sign || 'Unknown';
};

/**
 * Get sign index from transit data (with fallback calculation)
 * Returns sign number 1-12 (Aries=1, Pisces=12)
 */
export const getTransitSignIndex = (planet: TransitPlanetData): number => {
  if (planet.sign_index) return planet.sign_index;
  
  // Fallback: calculate from sign name
  const signNames = [
    'Aries', 'Taurus', 'Gemini', 'Cancer',
    'Leo', 'Virgo', 'Libra', 'Scorpio',
    'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
  ];
  
  const signName = getTransitSignName(planet);
  const index = signNames.indexOf(signName);
  return index >= 0 ? index + 1 : 1;
};

/**
 * Get nakshatra name from transit data (backward compatible)
 * Handles both string (old) and object (new) formats
 */
export const getTransitNakshatraName = (planet: TransitPlanetData): string => {
  const nak = planet.nakshatra;
  
  if (typeof nak === 'string') {
    return nak;  // Old format
  }
  
  if (typeof nak === 'object' && nak?.name) {
    return nak.name;  // New format
  }
  
  return 'Unknown';
};

/**
 * Get nakshatra pada from transit data (backward compatible)
 */
export const getTransitNakshatraPada = (planet: TransitPlanetData): number => {
  // Check if pada exists at top level (old format)
  if (planet.pada) {
    return planet.pada;
  }
  
  // Check if nakshatra is an object with pada (new format)
  const nak = planet.nakshatra;
  if (typeof nak === 'object' && nak?.pada) {
    return nak.pada;
  }
  
  return 1;  // Default fallback
};

/**
 * Format degrees for display
 */
export const formatDegrees = (degrees: number): string => {
  const deg = Math.floor(degrees);
  const min = Math.floor((degrees - deg) * 60);
  return `${deg}° ${min}'`;
};

/**
 * Get planet symbol
 */
export const getPlanetSymbol = (planetName: string): string => {
  const symbols: { [key: string]: string } = {
    'Sun': '☉',
    'Moon': '☽',
    'Mars': '♂',
    'Mercury': '☿',
    'Jupiter': '♃',
    'Venus': '♀',
    'Saturn': '♄',
    'Rahu': '☊',
    'Ketu': '☋'
  };
  return symbols[planetName] || '⭐';
};

/**
 * Get sign symbol
 */
export const getSignSymbol = (signName: string): string => {
  const symbols: { [key: string]: string } = {
    'Aries': '♈', 'Taurus': '♉', 'Gemini': '♊', 'Cancer': '♋',
    'Leo': '♌', 'Virgo': '♍', 'Libra': '♎', 'Scorpio': '♏',
    'Sagittarius': '♐', 'Capricorn': '♑', 'Aquarius': '♒', 'Pisces': '♓'
  };
  return symbols[signName] || '';
};
