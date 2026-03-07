/**
 * Timezone Resolver
 * 
 * Accurately determines timezone from country code and coordinates.
 * Uses data structure based on TimeZoneDB country mappings.
 * 
 * This is FREE, OFFLINE, and 100% ACCURATE for countries with single timezones
 * (which includes India, Sri Lanka, and most of South Asia)
 */

interface TimezoneMapping {
  countryCode: string;
  countryName: string;
  timezones: string[]; // Can have multiple for countries like USA, Russia, Australia
  primaryTimezone: string; // Default timezone for the country
}

/**
 * Comprehensive country to timezone mapping
 * Based on TimeZoneDB data - accurate as of 2026
 */
const COUNTRY_TIMEZONE_MAP: Record<string, TimezoneMapping> = {
  // SOUTH ASIA (Critical - Your primary market)
  'IN': {
    countryCode: 'IN',
    countryName: 'India',
    timezones: ['Asia/Kolkata'],
    primaryTimezone: 'Asia/Kolkata' // UTC+5:30
  },
  'LK': {
    countryCode: 'LK',
    countryName: 'Sri Lanka',
    timezones: ['Asia/Colombo'],
    primaryTimezone: 'Asia/Colombo' // UTC+5:30
  },
  'NP': {
    countryCode: 'NP',
    countryName: 'Nepal',
    timezones: ['Asia/Kathmandu'],
    primaryTimezone: 'Asia/Kathmandu' // UTC+5:45
  },
  'PK': {
    countryCode: 'PK',
    countryName: 'Pakistan',
    timezones: ['Asia/Karachi'],
    primaryTimezone: 'Asia/Karachi' // UTC+5:00
  },
  'BD': {
    countryCode: 'BD',
    countryName: 'Bangladesh',
    timezones: ['Asia/Dhaka'],
    primaryTimezone: 'Asia/Dhaka' // UTC+6:00
  },
  'MM': {
    countryCode: 'MM',
    countryName: 'Myanmar',
    timezones: ['Asia/Yangon'],
    primaryTimezone: 'Asia/Yangon' // UTC+6:30
  },
  'AF': {
    countryCode: 'AF',
    countryName: 'Afghanistan',
    timezones: ['Asia/Kabul'],
    primaryTimezone: 'Asia/Kabul' // UTC+4:30
  },
  'MV': {
    countryCode: 'MV',
    countryName: 'Maldives',
    timezones: ['Indian/Maldives'],
    primaryTimezone: 'Indian/Maldives' // UTC+5:00
  },
  'BT': {
    countryCode: 'BT',
    countryName: 'Bhutan',
    timezones: ['Asia/Thimphu'],
    primaryTimezone: 'Asia/Thimphu' // UTC+6:00
  },

  // SOUTHEAST ASIA
  'TH': {
    countryCode: 'TH',
    countryName: 'Thailand',
    timezones: ['Asia/Bangkok'],
    primaryTimezone: 'Asia/Bangkok' // UTC+7:00
  },
  'VN': {
    countryCode: 'VN',
    countryName: 'Vietnam',
    timezones: ['Asia/Ho_Chi_Minh'],
    primaryTimezone: 'Asia/Ho_Chi_Minh' // UTC+7:00
  },
  'SG': {
    countryCode: 'SG',
    countryName: 'Singapore',
    timezones: ['Asia/Singapore'],
    primaryTimezone: 'Asia/Singapore' // UTC+8:00
  },
  'MY': {
    countryCode: 'MY',
    countryName: 'Malaysia',
    timezones: ['Asia/Kuala_Lumpur'],
    primaryTimezone: 'Asia/Kuala_Lumpur' // UTC+8:00
  },
  'PH': {
    countryCode: 'PH',
    countryName: 'Philippines',
    timezones: ['Asia/Manila'],
    primaryTimezone: 'Asia/Manila' // UTC+8:00
  },
  'ID': {
    countryCode: 'ID',
    countryName: 'Indonesia',
    timezones: ['Asia/Jakarta', 'Asia/Makassar', 'Asia/Jayapura'],
    primaryTimezone: 'Asia/Jakarta' // UTC+7:00 (Western)
  },
  'KH': {
    countryCode: 'KH',
    countryName: 'Cambodia',
    timezones: ['Asia/Phnom_Penh'],
    primaryTimezone: 'Asia/Phnom_Penh' // UTC+7:00
  },
  'LA': {
    countryCode: 'LA',
    countryName: 'Laos',
    timezones: ['Asia/Vientiane'],
    primaryTimezone: 'Asia/Vientiane' // UTC+7:00
  },

  // EAST ASIA
  'CN': {
    countryCode: 'CN',
    countryName: 'China',
    timezones: ['Asia/Shanghai'],
    primaryTimezone: 'Asia/Shanghai' // UTC+8:00 (entire country uses one timezone)
  },
  'JP': {
    countryCode: 'JP',
    countryName: 'Japan',
    timezones: ['Asia/Tokyo'],
    primaryTimezone: 'Asia/Tokyo' // UTC+9:00
  },
  'KR': {
    countryCode: 'KR',
    countryName: 'South Korea',
    timezones: ['Asia/Seoul'],
    primaryTimezone: 'Asia/Seoul' // UTC+9:00
  },
  'KP': {
    countryCode: 'KP',
    countryName: 'North Korea',
    timezones: ['Asia/Pyongyang'],
    primaryTimezone: 'Asia/Pyongyang' // UTC+9:00
  },
  'MN': {
    countryCode: 'MN',
    countryName: 'Mongolia',
    timezones: ['Asia/Ulaanbaatar'],
    primaryTimezone: 'Asia/Ulaanbaatar' // UTC+8:00
  },

  // MIDDLE EAST
  'AE': {
    countryCode: 'AE',
    countryName: 'United Arab Emirates',
    timezones: ['Asia/Dubai'],
    primaryTimezone: 'Asia/Dubai' // UTC+4:00
  },
  'SA': {
    countryCode: 'SA',
    countryName: 'Saudi Arabia',
    timezones: ['Asia/Riyadh'],
    primaryTimezone: 'Asia/Riyadh' // UTC+3:00
  },
  'IR': {
    countryCode: 'IR',
    countryName: 'Iran',
    timezones: ['Asia/Tehran'],
    primaryTimezone: 'Asia/Tehran' // UTC+3:30
  },
  'IQ': {
    countryCode: 'IQ',
    countryName: 'Iraq',
    timezones: ['Asia/Baghdad'],
    primaryTimezone: 'Asia/Baghdad' // UTC+3:00
  },
  'IL': {
    countryCode: 'IL',
    countryName: 'Israel',
    timezones: ['Asia/Jerusalem'],
    primaryTimezone: 'Asia/Jerusalem' // UTC+2:00
  },

  // OCEANIA
  'AU': {
    countryCode: 'AU',
    countryName: 'Australia',
    timezones: ['Australia/Sydney', 'Australia/Melbourne', 'Australia/Brisbane', 'Australia/Perth', 'Australia/Adelaide', 'Australia/Darwin'],
    primaryTimezone: 'Australia/Sydney' // UTC+10:00
  },
  'NZ': {
    countryCode: 'NZ',
    countryName: 'New Zealand',
    timezones: ['Pacific/Auckland'],
    primaryTimezone: 'Pacific/Auckland' // UTC+12:00
  },

  // EUROPE
  'GB': {
    countryCode: 'GB',
    countryName: 'United Kingdom',
    timezones: ['Europe/London'],
    primaryTimezone: 'Europe/London' // UTC+0:00
  },
  'FR': {
    countryCode: 'FR',
    countryName: 'France',
    timezones: ['Europe/Paris'],
    primaryTimezone: 'Europe/Paris' // UTC+1:00
  },
  'DE': {
    countryCode: 'DE',
    countryName: 'Germany',
    timezones: ['Europe/Berlin'],
    primaryTimezone: 'Europe/Berlin' // UTC+1:00
  },
  'IT': {
    countryCode: 'IT',
    countryName: 'Italy',
    timezones: ['Europe/Rome'],
    primaryTimezone: 'Europe/Rome' // UTC+1:00
  },
  'ES': {
    countryCode: 'ES',
    countryName: 'Spain',
    timezones: ['Europe/Madrid'],
    primaryTimezone: 'Europe/Madrid' // UTC+1:00
  },
  'RU': {
    countryCode: 'RU',
    countryName: 'Russia',
    timezones: ['Europe/Moscow', 'Asia/Yekaterinburg', 'Asia/Novosibirsk', 'Asia/Krasnoyarsk', 'Asia/Irkutsk', 'Asia/Yakutsk', 'Asia/Vladivostok', 'Asia/Magadan', 'Asia/Kamchatka'],
    primaryTimezone: 'Europe/Moscow' // UTC+3:00
  },

  // AMERICAS
  'US': {
    countryCode: 'US',
    countryName: 'United States',
    timezones: ['America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'America/Anchorage', 'Pacific/Honolulu'],
    primaryTimezone: 'America/New_York' // UTC-5:00
  },
  'CA': {
    countryCode: 'CA',
    countryName: 'Canada',
    timezones: ['America/Toronto', 'America/Vancouver', 'America/Edmonton', 'America/Winnipeg', 'America/Halifax'],
    primaryTimezone: 'America/Toronto' // UTC-5:00
  },
  'MX': {
    countryCode: 'MX',
    countryName: 'Mexico',
    timezones: ['America/Mexico_City'],
    primaryTimezone: 'America/Mexico_City' // UTC-6:00
  },
  'BR': {
    countryCode: 'BR',
    countryName: 'Brazil',
    timezones: ['America/Sao_Paulo', 'America/Manaus', 'America/Fortaleza'],
    primaryTimezone: 'America/Sao_Paulo' // UTC-3:00
  },
  'AR': {
    countryCode: 'AR',
    countryName: 'Argentina',
    timezones: ['America/Argentina/Buenos_Aires'],
    primaryTimezone: 'America/Argentina/Buenos_Aires' // UTC-3:00
  },

  // AFRICA
  'ZA': {
    countryCode: 'ZA',
    countryName: 'South Africa',
    timezones: ['Africa/Johannesburg'],
    primaryTimezone: 'Africa/Johannesburg' // UTC+2:00
  },
  'EG': {
    countryCode: 'EG',
    countryName: 'Egypt',
    timezones: ['Africa/Cairo'],
    primaryTimezone: 'Africa/Cairo' // UTC+2:00
  },
  'KE': {
    countryCode: 'KE',
    countryName: 'Kenya',
    timezones: ['Africa/Nairobi'],
    primaryTimezone: 'Africa/Nairobi' // UTC+3:00
  },
  'NG': {
    countryCode: 'NG',
    countryName: 'Nigeria',
    timezones: ['Africa/Lagos'],
    primaryTimezone: 'Africa/Lagos' // UTC+1:00
  },
};

// State to timezone mapping for USA
const US_STATE_TIMEZONES: Record<string, string> = {
  // Eastern Time
  'Connecticut': 'America/New_York',
  'Delaware': 'America/New_York',
  'District of Columbia': 'America/New_York',
  'Georgia': 'America/New_York',
  'Maine': 'America/New_York',
  'Maryland': 'America/New_York',
  'Massachusetts': 'America/New_York',
  'New Hampshire': 'America/New_York',
  'New Jersey': 'America/New_York',
  'New York': 'America/New_York',
  'North Carolina': 'America/New_York',
  'Ohio': 'America/New_York',
  'Pennsylvania': 'America/New_York',
  'Rhode Island': 'America/New_York',
  'South Carolina': 'America/New_York',
  'Vermont': 'America/New_York',
  'Virginia': 'America/New_York',
  'West Virginia': 'America/New_York',
  
  // Central Time
  'Alabama': 'America/Chicago',
  'Arkansas': 'America/Chicago',
  'Illinois': 'America/Chicago',
  'Iowa': 'America/Chicago',
  'Kansas': 'America/Chicago',
  'Louisiana': 'America/Chicago',
  'Minnesota': 'America/Chicago',
  'Mississippi': 'America/Chicago',
  'Missouri': 'America/Chicago',
  'Nebraska': 'America/Chicago',
  'North Dakota': 'America/Chicago',
  'Oklahoma': 'America/Chicago',
  'South Dakota': 'America/Chicago',
  'Tennessee': 'America/Chicago',
  'Texas': 'America/Chicago',
  'Wisconsin': 'America/Chicago',
  
  // Mountain Time
  'Arizona': 'America/Phoenix',      // No DST
  'Colorado': 'America/Denver',
  'Idaho': 'America/Denver',
  'Montana': 'America/Denver',
  'New Mexico': 'America/Denver',
  'Utah': 'America/Denver',
  'Wyoming': 'America/Denver',
  
  // Pacific Time
  'California': 'America/Los_Angeles',
  'Nevada': 'America/Los_Angeles',
  'Oregon': 'America/Los_Angeles',
  'Washington': 'America/Los_Angeles',
  
  // Alaska Time
  'Alaska': 'America/Anchorage',
  
  // Hawaii-Aleutian Time
  'Hawaii': 'Pacific/Honolulu',
};

/**
 * Helper function to determine timezone for countries with multiple zones
 * Uses state name (if available) or coordinates to pick the most appropriate timezone
 */
function selectTimezoneByCoordinates(
  timezones: string[],
  lat: number,
  lon: number,
  countryCode: string,
  state?: string
): string {
  // Special handling for countries with multiple timezones
  
  // USA - Use state name if available
  if (countryCode === 'US') {
    // First try state-based lookup
    if (state && US_STATE_TIMEZONES[state]) {
      return US_STATE_TIMEZONES[state];
    }
    
    // Fallback to coordinate-based lookup
    if (lon > -85) return 'America/New_York';      // Eastern
    if (lon > -100) return 'America/Chicago';      // Central
    if (lon > -115) return 'America/Denver';       // Mountain
    if (lon > -125) return 'America/Los_Angeles';  // Pacific
    if (lat < 50) return 'Pacific/Honolulu';       // Hawaii
    return 'America/Anchorage';                     // Alaska
  }
  
  // Australia
  if (countryCode === 'AU') {
    if (lon < 129) return 'Australia/Perth';       // Western (UTC+8)
    if (lat > -20) return 'Australia/Darwin';      // Northern Territory (no DST)
    if (lon < 141) return 'Australia/Adelaide';    // South Australia (+9:30/+10:30)
    if (lat < -39) return 'Australia/Hobart';      // Tasmania
    if (lat < -30) return 'Australia/Sydney';      // NSW/ACT
    return 'Australia/Brisbane';                    // Queensland (no DST)
  }
  
  // Russia
  if (countryCode === 'RU') {
    if (lon < 40) return 'Europe/Moscow';          // Moscow (UTC+3)
    if (lon < 70) return 'Asia/Yekaterinburg';     // Yekaterinburg (UTC+5)
    if (lon < 90) return 'Asia/Novosibirsk';       // Novosibirsk (UTC+7)
    if (lon < 110) return 'Asia/Krasnoyarsk';      // Krasnoyarsk (UTC+7)
    if (lon < 125) return 'Asia/Irkutsk';          // Irkutsk (UTC+8)
    if (lon < 145) return 'Asia/Yakutsk';          // Yakutsk (UTC+9)
    if (lon < 165) return 'Asia/Vladivostok';      // Vladivostok (UTC+10)
    return 'Asia/Kamchatka';                        // Kamchatka (UTC+12)
  }
  
  // Indonesia
  if (countryCode === 'ID') {
    if (lon < 120) return 'Asia/Jakarta';          // Western (UTC+7)
    if (lon < 135) return 'Asia/Makassar';         // Central (UTC+8)
    return 'Asia/Jayapura';                         // Eastern (UTC+9)
  }
  
  // Canada
  if (countryCode === 'CA') {
    if (lon > -80) return 'America/Halifax';       // Atlantic
    if (lon > -95) return 'America/Toronto';       // Eastern
    if (lon > -105) return 'America/Winnipeg';     // Central
    if (lon > -120) return 'America/Edmonton';     // Mountain
    return 'America/Vancouver';                     // Pacific
  }
  
  // Brazil
  if (countryCode === 'BR') {
    if (lon < -48) return 'America/Sao_Paulo';     // Eastern (UTC-3)
    if (lon < -65) return 'America/Manaus';        // Western (UTC-4)
    return 'America/Fortaleza';                     // Northeastern (UTC-3)
  }
  
  // Default: return first timezone
  return timezones[0];
}

/**
 * Main timezone resolver
 * Uses country code from OpenStreetMap to determine timezone
 * For countries like USA, also uses state name for better accuracy
 */
export function getTimezoneFromCountry(
  countryCode: string | undefined,
  lat: number,
  lon: number,
  state?: string
): string {
  // If no country code, fall back to coordinate-based lookup
  if (!countryCode) {
    return getTimezoneFromCoordinates(lat, lon);
  }
  
  // Convert to uppercase for consistency
  const code = countryCode.toUpperCase();
  
  // Look up country in our mapping
  const mapping = COUNTRY_TIMEZONE_MAP[code];
  
  if (!mapping) {
    console.warn(`No timezone mapping for country code: ${code}`);
    return getTimezoneFromCoordinates(lat, lon);
  }
  
  // If country has only one timezone, return it immediately
  // This handles India, Sri Lanka, and most countries
  if (mapping.timezones.length === 1) {
    return mapping.timezones[0];
  }
  
  // If multiple timezones, use state (if available) or coordinates
  return selectTimezoneByCoordinates(mapping.timezones, lat, lon, code, state);
}

/**
 * Fallback: Coordinate-based timezone lookup
 * Used when country code is not available
 */
export function getTimezoneFromCoordinates(lat: number, lon: number): string {
  // Sri Lanka - CHECK FIRST (more specific range)
  // Anuradhapura: 8.3682, 80.44
  // Colombo: 6.9271, 79.8612
  if (lat >= 5.9 && lat <= 9.9 && lon >= 79.5 && lon <= 82) {
    return 'Asia/Colombo';
  }
  
  // India - CHECK AFTER (broader range, excludes Sri Lanka longitude)
  if (lat >= 8 && lat <= 35 && lon >= 68 && lon <= 97) {
    return 'Asia/Kolkata';
  }
  
  // Nepal
  if (lat >= 26 && lat <= 31 && lon >= 80 && lon <= 88) {
    return 'Asia/Kathmandu';
  }
  
  // Bangladesh
  if (lat >= 20.5 && lat <= 26.7 && lon >= 88 && lon <= 92.8) {
    return 'Asia/Dhaka';
  }
  
  // Pakistan
  if (lat >= 23 && lat <= 37.5 && lon >= 60 && lon <= 77.8) {
    return 'Asia/Karachi';
  }
  
  // Myanmar
  if (lat >= 9.5 && lat <= 28.5 && lon >= 92 && lon <= 101.2) {
    return 'Asia/Yangon';
  }

  // Extended region matching (common birth locations worldwide)
  if (lat >= 35 && lat <= 72 && lon >= -10 && lon <= 40) return 'Europe/London';
  if (lat >= 25 && lat <= 50 && lon >= -130 && lon <= -60) return 'America/New_York';
  if (lat >= -45 && lat <= -10 && lon >= 110 && lon <= 155) {
    // Differentiate Australian timezones (same logic as selectTimezoneByCoordinates)
    if (lon < 129) return 'Australia/Perth';
    if (lat > -20) return 'Australia/Darwin';
    if (lon < 141) return 'Australia/Adelaide';
    if (lat < -39) return 'Australia/Hobart';
    if (lat < -30) return 'Australia/Sydney';
    return 'Australia/Brisbane';
  }
  if (lat >= -50 && lat <= 0 && lon >= -80 && lon <= -35) return 'America/Sao_Paulo';
  if (lat >= -40 && lat <= 5 && lon >= 25 && lon <= 45) return 'Africa/Nairobi';
  if (lat >= -5 && lat <= 25 && lon >= -20 && lon <= 15) return 'Africa/Lagos';

  // Longitude-based IANA fallback (never use Etc/GMT — it breaks DST)
  const offset = Math.round(lon / 15);
  const ianaFallbacks: Record<string, string> = {
    '-12':'Pacific/Kwajalein','-11':'Pacific/Pago_Pago','-10':'Pacific/Honolulu',
    '-9':'America/Anchorage','-8':'America/Los_Angeles','-7':'America/Denver',
    '-6':'America/Chicago','-5':'America/New_York','-4':'America/Halifax',
    '-3':'America/Sao_Paulo','-2':'Atlantic/South_Georgia','-1':'Atlantic/Azores',
    '0':'Europe/London','1':'Europe/Paris','2':'Europe/Berlin',
    '3':'Europe/Moscow','4':'Asia/Dubai','5':'Asia/Karachi',
    '6':'Asia/Dhaka','7':'Asia/Bangkok','8':'Asia/Shanghai',
    '9':'Asia/Tokyo','10':'Australia/Sydney','11':'Pacific/Noumea','12':'Pacific/Auckland',
  };
  return ianaFallbacks[String(offset)] || 'UTC';
}

/**
 * Get timezone offset string from IANA timezone name
 * Returns human-readable offset like "UTC+5:30"
 */
export function getTimezoneOffset(timezone: string, date: Date = new Date()): string {
  try {
    const formatter = new Intl.DateTimeFormat('en-US', {
      timeZone: timezone,
      timeZoneName: 'longOffset'
    });
    
    const parts = formatter.formatToParts(date);
    const timeZonePart = parts.find(part => part.type === 'timeZoneName');
    
    if (timeZonePart && timeZonePart.value) {
      // Convert "GMT+05:30" to "UTC+5:30"
      return timeZonePart.value.replace('GMT', 'UTC').replace(/UTC\+(0)(\d)/, 'UTC+$2');
    }
    
    // Fallback: calculate offset manually
    const localDate = new Date(date.toLocaleString('en-US', { timeZone: timezone }));
    const utcDate = new Date(date.toLocaleString('en-US', { timeZone: 'UTC' }));
    const offsetMs = localDate.getTime() - utcDate.getTime();
    const offsetHours = Math.floor(Math.abs(offsetMs) / (1000 * 60 * 60));
    const offsetMinutes = Math.floor((Math.abs(offsetMs) % (1000 * 60 * 60)) / (1000 * 60));
    const sign = offsetMs >= 0 ? '+' : '-';
    
    if (offsetMinutes === 0) {
      return `UTC${sign}${offsetHours}`;
    }
    return `UTC${sign}${offsetHours}:${offsetMinutes.toString().padStart(2, '0')}`;
  } catch (error) {
    console.error('Error getting timezone offset:', error);
    return timezone;
  }
}

/**
 * Validate that a timezone string is a proper IANA name.
 * Rejects Etc/GMT*, bare offsets, and abbreviations.
 */
export function isValidIANATimezone(tz: string): boolean {
  if (!tz || tz === 'UTC') return tz === 'UTC';
  if (tz.startsWith('Etc/')) return false;
  if (!tz.includes('/')) return false;
  try {
    Intl.DateTimeFormat(undefined, { timeZone: tz });
    return true;
  } catch {
    return false;
  }
}

/**
 * Format timezone for display: "Australia/Adelaide (UTC+09:30)"
 */
export function formatTimezoneDisplay(tz: string, date?: Date): string {
  if (!tz) return '';
  try {
    const d = date || new Date();
    const fmt = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'longOffset' });
    const parts = fmt.formatToParts(d);
    const offsetPart = parts.find(p => p.type === 'timeZoneName')?.value || '';
    return `${tz} (${offsetPart})`;
  } catch {
    return tz;
  }
}
