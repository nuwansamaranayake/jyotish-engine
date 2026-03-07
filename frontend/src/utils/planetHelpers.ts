/**
 * Planet Helper Utilities
 * 
 * Provides backward-compatible accessor functions for planet data
 * that work with both old and new API schema versions.
 */

import type { PlanetPosition, NakshatraInfo } from '../types/chart.types';

/**
 * Get planet name (backward compatible)
 * Works with both 'name' (new) and 'planet' (deprecated) fields
 */
export const getPlanetName = (planet: PlanetPosition): string => {
  return planet.name || planet.planet || 'Unknown';
};

/**
 * Get sign name (backward compatible)
 * Works with both 'sign_name' (new) and 'sign' (deprecated) fields
 */
export const getSignName = (planet: PlanetPosition): string => {
  return planet.sign_name || planet.sign || 'Unknown';
};

/**
 * Get sign index (with fallback calculation)
 * Returns sign number 1-12 (Aries=1, Pisces=12)
 */
export const getSignIndex = (planet: PlanetPosition): number => {
  if (planet.sign_index) return planet.sign_index;
  
  // Fallback: calculate from sign name
  const signNames = [
    'Aries', 'Taurus', 'Gemini', 'Cancer',
    'Leo', 'Virgo', 'Libra', 'Scorpio',
    'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
  ];
  
  const signName = getSignName(planet);
  const index = signNames.indexOf(signName);
  return index >= 0 ? index + 1 : 1;
};

/**
 * Get nakshatra name (backward compatible)
 * Handles both string (old) and object (new) formats
 */
export const getNakshatraName = (planet: PlanetPosition): string => {
  const nak = planet.nakshatra;
  
  if (typeof nak === 'string') {
    return nak;  // Old format
  }
  
  if (typeof nak === 'object' && nak?.name) {
    return nak.name;  // New format
  }
  
  return 'Unknown';  // Fallback
};

/**
 * Get nakshatra pada (backward compatible)
 * Returns pada number 1-4
 */
export const getNakshatraPada = (planet: PlanetPosition): number => {
  const nak = planet.nakshatra;
  
  if (typeof nak === 'object' && nak?.pada) {
    return nak.pada;
  }
  
  return 1;  // Default fallback
};

/**
 * Get nakshatra number (new feature)
 * Returns nakshatra number 1-27
 */
export const getNakshatraNumber = (planet: PlanetPosition): number => {
  const nak = planet.nakshatra;
  
  if (typeof nak === 'object' && nak?.number) {
    return nak.number;
  }
  
  return 1;  // Default fallback
};

/**
 * Check if planet is in fire sign
 * Fire signs: Aries (1), Leo (5), Sagittarius (9)
 */
export const isInFireSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [1, 5, 9].includes(index);
};

/**
 * Check if planet is in earth sign
 * Earth signs: Taurus (2), Virgo (6), Capricorn (10)
 */
export const isInEarthSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [2, 6, 10].includes(index);
};

/**
 * Check if planet is in air sign
 * Air signs: Gemini (3), Libra (7), Aquarius (11)
 */
export const isInAirSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [3, 7, 11].includes(index);
};

/**
 * Check if planet is in water sign
 * Water signs: Cancer (4), Scorpio (8), Pisces (12)
 */
export const isInWaterSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [4, 8, 12].includes(index);
};

/**
 * Get element name for a sign
 */
export const getSignElement = (planet: PlanetPosition): string => {
  if (isInFireSign(planet)) return 'Fire';
  if (isInEarthSign(planet)) return 'Earth';
  if (isInAirSign(planet)) return 'Air';
  if (isInWaterSign(planet)) return 'Water';
  return 'Unknown';
};

/**
 * Check if planet is in cardinal sign
 * Cardinal signs: Aries (1), Cancer (4), Libra (7), Capricorn (10)
 */
export const isInCardinalSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [1, 4, 7, 10].includes(index);
};

/**
 * Check if planet is in fixed sign
 * Fixed signs: Taurus (2), Leo (5), Scorpio (8), Aquarius (11)
 */
export const isInFixedSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [2, 5, 8, 11].includes(index);
};

/**
 * Check if planet is in mutable sign
 * Mutable signs: Gemini (3), Virgo (6), Sagittarius (9), Pisces (12)
 */
export const isInMutableSign = (planet: PlanetPosition): boolean => {
  const index = getSignIndex(planet);
  return [3, 6, 9, 12].includes(index);
};

/**
 * Get modality (quality) of sign
 */
export const getSignModality = (planet: PlanetPosition): string => {
  if (isInCardinalSign(planet)) return 'Cardinal';
  if (isInFixedSign(planet)) return 'Fixed';
  if (isInMutableSign(planet)) return 'Mutable';
  return 'Unknown';
};

/**
 * Get opposite sign index
 * Example: Aries (1) opposite is Libra (7)
 */
export const getOppositeSignIndex = (signIndex: number): number => {
  return ((signIndex + 6 - 1) % 12) + 1;
};

/**
 * Get sign name from index
 */
export const getSignNameFromIndex = (signIndex: number): string => {
  const signNames = [
    'Aries', 'Taurus', 'Gemini', 'Cancer',
    'Leo', 'Virgo', 'Libra', 'Scorpio',
    'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
  ];
  
  if (signIndex >= 1 && signIndex <= 12) {
    return signNames[signIndex - 1];
  }
  
  return 'Unknown';
};

/**
 * Format planet position for display
 */
export const formatPlanetPosition = (planet: PlanetPosition): string => {
  const name = getPlanetName(planet);
  const sign = getSignName(planet);
  const degrees = Math.floor(planet.longitude_in_rashi);
  const minutes = Math.floor((planet.longitude_in_rashi - degrees) * 60);
  
  return `${name} ${degrees}°${minutes}' ${sign}`;
};

/**
 * Format nakshatra for display
 */
export const formatNakshatra = (planet: PlanetPosition): string => {
  const name = getNakshatraName(planet);
  const pada = getNakshatraPada(planet);
  const number = getNakshatraNumber(planet);
  
  return `${name} (${number}) Pada ${pada}`;
};

/**
 * Check if two planets are in the same sign
 */
export const areInSameSign = (planet1: PlanetPosition, planet2: PlanetPosition): boolean => {
  return getSignIndex(planet1) === getSignIndex(planet2);
};

/**
 * Check if two planets are in opposite signs
 */
export const areInOppositeSign = (planet1: PlanetPosition, planet2: PlanetPosition): boolean => {
  const index1 = getSignIndex(planet1);
  const index2 = getSignIndex(planet2);
  const opposite = getOppositeSignIndex(index1);
  return index2 === opposite;
};

/**
 * Calculate angular distance between two planets
 */
export const getAngularDistance = (planet1: PlanetPosition, planet2: PlanetPosition): number => {
  const diff = Math.abs(planet1.longitude - planet2.longitude);
  return diff > 180 ? 360 - diff : diff;
};

/**
 * Get chart access helper (backward compatible)
 * Helps access d1_lagna while supporting old d1_rashi key
 */
export const getD1Chart = (charts: any) => {
  return charts?.d1_lagna || charts?.d1_rashi;
};

/**
 * Get all planets from chart (helper)
 */
export const getAllPlanets = (chart: any): PlanetPosition[] => {
  if (!chart || !chart.planets) return [];
  return chart.planets;
};

/**
 * Find planet by name in chart
 */
export const findPlanet = (chart: any, planetName: string): PlanetPosition | undefined => {
  const planets = getAllPlanets(chart);
  return planets.find(p => 
    getPlanetName(p).toLowerCase() === planetName.toLowerCase()
  );
};

/**
 * Get planets in a specific sign
 */
export const getPlanetsInSign = (chart: any, signName: string): PlanetPosition[] => {
  const planets = getAllPlanets(chart);
  return planets.filter(p => 
    getSignName(p).toLowerCase() === signName.toLowerCase()
  );
};

/**
 * Get planets in a specific house
 */
export const getPlanetsInHouse = (chart: any, houseNumber: number): PlanetPosition[] => {
  const planets = getAllPlanets(chart);
  return planets.filter(p => p.house === houseNumber);
};

/**
 * Check if planet is retrograde
 */
export const isRetrograde = (planet: PlanetPosition): boolean => {
  return planet.is_retrograde === true;
};

/**
 * Format retrograde indicator
 */
export const getRetrogradeIndicator = (planet: PlanetPosition): string => {
  return isRetrograde(planet) ? ' (R)' : '';
};

/**
 * Get full planet display name with retrograde indicator
 */
export const getFullPlanetDisplay = (planet: PlanetPosition): string => {
  return `${getPlanetName(planet)}${getRetrogradeIndicator(planet)}`;
};
