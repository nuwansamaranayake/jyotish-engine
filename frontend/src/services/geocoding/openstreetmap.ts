import axios from 'axios';
import { getTimezoneFromCountry, getTimezoneOffset } from './timezone-resolver';

interface OSMLocation {
  display_name: string;
  lat: string;
  lon: string;
  address: {
    city?: string;
    town?: string;
    village?: string;
    state?: string;
    country?: string;
    country_code?: string; // Critical: ISO 3166-1 alpha-2 code (e.g., "in", "lk", "us")
  };
}

interface Location {
  displayName: string;
  lat: number;
  lon: number;
  city?: string;
  state?: string;
  country?: string;
  countryCode?: string;
  timezone: string; // IANA timezone name (e.g., "Asia/Colombo")
  timezoneOffset: string; // Human-readable offset (e.g., "UTC+5:30")
}

export const geocodingService = {
  async search(query: string): Promise<Location[]> {
    if (!query.trim()) return [];
    
    try {
      const response = await axios.get(
        'https://nominatim.openstreetmap.org/search',
        {
          params: {
            q: query,
            format: 'json',
            addressdetails: 1,
            limit: 10,
          },
          headers: {
            'User-Agent': 'JyotishEngine/1.0',
          },
        }
      );
      
      return response.data.map((loc: OSMLocation) => {
        const lat = parseFloat(loc.lat);
        const lon = parseFloat(loc.lon);
        const countryCode = loc.address?.country_code;
        const state = loc.address?.state;
        
        // Get accurate timezone using country code, state (for USA), and coordinates
        // India → "Asia/Kolkata" (UTC+5:30)
        // Sri Lanka → "Asia/Colombo" (UTC+5:30) 
        // USA → Uses state name (e.g., "California" → "America/Los_Angeles")
        const timezone = getTimezoneFromCountry(countryCode, lat, lon, state);
        const timezoneOffset = getTimezoneOffset(timezone);
        
        return {
          displayName: loc.display_name,
          lat,
          lon,
          city: loc.address?.city || loc.address?.town || loc.address?.village,
          state,
          country: loc.address?.country,
          countryCode: countryCode?.toUpperCase(),
          timezone, // IANA name: "Asia/Colombo"
          timezoneOffset, // Human-readable: "UTC+5:30"
        };
      });
    } catch (error) {
      console.error('Geocoding error:', error);
      throw new Error('Location search failed');
    }
  },
  
  async getTimezone(lat: number, lon: number): Promise<string> {
    // This method is now deprecated - timezone is provided in search results
    // Kept for backward compatibility
    return getTimezoneFromCountry(undefined, lat, lon);
  },
};
