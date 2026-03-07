/**
 * Geocoding Service
 * Uses OpenStreetMap Nominatim (free) and backend timezone API
 */

import axios from 'axios';
import api from './api';

// Define LocationResult inline to avoid import issues
interface LocationResult {
  name: string;
  latitude: number;
  longitude: number;
  timezone: string;
  country: string;
}

export const geocodingService = {
  /**
   * Search locations using OpenStreetMap Nominatim
   */
  async searchLocations(query: string): Promise<LocationResult[]> {
    if (query.length < 3) return [];

    try {
      const response = await axios.get(
        'https://nominatim.openstreetmap.org/search',
        {
          params: {
            q: query,
            format: 'json',
            addressdetails: 1,
            limit: 5,
          },
          headers: {
            'User-Agent': 'VedicAstroEngine/1.0',
          },
        }
      );

      // Map results and get timezone for each
      const results = await Promise.all(
        response.data.map(async (item: any) => {
          const latitude = parseFloat(item.lat);
          const longitude = parseFloat(item.lon);
          const timezone = await this.getTimezoneFromCoords(latitude, longitude);

          return {
            name: item.display_name,
            latitude,
            longitude,
            timezone,
            country: item.address?.country || '',
          };
        })
      );

      return results;
    } catch (error) {
      console.error('Location search error:', error);
      return [];
    }
  },

  /**
   * Get timezone from coordinates using backend API
   */
  async getTimezoneFromCoords(lat: number, lon: number): Promise<string> {
    try {
      const response = await api.get('/api/v2/utils/timezone', {
        params: {
          latitude: lat,
          longitude: lon,
        },
      });
      return response.data.timezone;
    } catch (error) {
      console.error('Timezone lookup error:', error);
      return 'UTC'; // Fallback to UTC
    }
  },
};
