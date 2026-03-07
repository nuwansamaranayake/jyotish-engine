export interface TransitLocation {
  latitude: number;
  longitude: number;
  timezone: string;
  locationName?: string;
}

export interface TransitRequestParams {
  transitDate?: string;  // YYYY-MM-DD
  transitTime?: string;  // HH:MM
  transitLocation?: TransitLocation;
}

export interface TransitFilters extends TransitRequestParams {
  // Future: could add planet filters, house filters, etc.
}
