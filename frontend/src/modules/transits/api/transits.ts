import { apiClient } from '@/services/api/client';
import type { BirthData } from '@/shared/types';
import type { TransitRequestParams } from '../types/transit';

export const transitsAPI = {
  async calculate(birthData: BirthData, params?: TransitRequestParams) {
    const payload: any = {
      birth_data: birthData
    };

    // Add optional transit parameters
    if (params?.transitDate) {
      payload.transit_date = params.transitDate;
    }
    if (params?.transitTime) {
      payload.transit_time = params.transitTime;
    }
    if (params?.transitLocation) {
      payload.transit_latitude = params.transitLocation.latitude;
      payload.transit_longitude = params.transitLocation.longitude;
      payload.transit_timezone = params.transitLocation.timezone;
    }

    const response = await apiClient.post('/transits/current', payload);
    return response.data;
  }
};
