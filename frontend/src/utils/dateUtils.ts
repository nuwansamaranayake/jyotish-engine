/**
 * Date Utility Functions
 * 
 * Provides timezone-safe date formatting for dates returned by the backend.
 * The backend returns dates in ISO 8601 format (YYYY-MM-DD) which should be
 * treated as calendar dates, not timestamps.
 */

/**
 * Parse a date string without timezone conversion.
 * 
 * JavaScript's `new Date(dateString)` treats YYYY-MM-DD strings as UTC midnight,
 * which then gets converted to local timezone, potentially showing the wrong day.
 * 
 * This function parses the date components directly to create a local date
 * representing the correct calendar day.
 * 
 * @param dateStr - Date string in YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS format
 * @returns Date object representing the calendar date (no timezone conversion)
 */
export function parseDateSafe(dateStr: string): Date {
  // Remove time component if present (split by 'T')
  const datePart = dateStr.split('T')[0];
  
  // Parse year, month, day as numbers
  const [year, month, day] = datePart.split('-').map(Number);
  
  // Create date using local timezone (month is 0-indexed in JavaScript)
  return new Date(year, month - 1, day);
}

/**
 * Format a date string for display without timezone conversion.
 * 
 * @param dateStr - Date string in YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS format
 * @param locale - Locale for formatting (default: 'en-US')
 * @param options - Intl.DateTimeFormat options
 * @returns Formatted date string
 * 
 * @example
 * formatDateSafe('2025-09-03') // Returns: "Sep 3, 2025"
 * formatDateSafe('2025-09-03', 'en-US', { month: 'long' }) // Returns: "September 3, 2025"
 */
export function formatDateSafe(
  dateStr: string,
  locale: string = 'en-US',
  options: Intl.DateTimeFormatOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  }
): string {
  const date = parseDateSafe(dateStr);
  return date.toLocaleDateString(locale, options);
}

/**
 * Format a date string in long format (e.g., "September 3, 2025")
 * 
 * @param dateStr - Date string in YYYY-MM-DD format
 * @returns Formatted date string in long format
 */
export function formatDateLong(dateStr: string): string {
  return formatDateSafe(dateStr, 'en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
}

/**
 * Format a date string in short format (e.g., "9/3/2025")
 * 
 * @param dateStr - Date string in YYYY-MM-DD format
 * @returns Formatted date string in short format
 */
export function formatDateShort(dateStr: string): string {
  return formatDateSafe(dateStr, 'en-US', {
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
  });
}

/**
 * Check if a date is between a start and end date (inclusive).
 * All dates are parsed without timezone conversion.
 * 
 * @param checkDate - Date to check (can be Date object or string)
 * @param startDate - Start date string (YYYY-MM-DD)
 * @param endDate - End date string (YYYY-MM-DD)
 * @returns True if checkDate is between startDate and endDate
 * 
 * @example
 * isDateBetween(new Date(), '2025-01-01', '2025-12-31')
 */
export function isDateBetween(
  checkDate: Date | string,
  startDate: string,
  endDate: string
): boolean {
  const check = typeof checkDate === 'string' ? parseDateSafe(checkDate) : checkDate;
  const start = parseDateSafe(startDate);
  const end = parseDateSafe(endDate);
  
  // Set all times to midnight for accurate day comparison
  check.setHours(0, 0, 0, 0);
  start.setHours(0, 0, 0, 0);
  end.setHours(0, 0, 0, 0);
  
  return start <= check && check < end;
}

/**
 * Check if a date period is currently active.
 * 
 * @param startDate - Start date string (YYYY-MM-DD)
 * @param endDate - End date string (YYYY-MM-DD)
 * @returns True if current date is within the period
 */
export function isCurrentPeriod(startDate: string, endDate: string): boolean {
  return isDateBetween(new Date(), startDate, endDate);
}

/**
 * Calculate the number of days between two dates.
 * 
 * @param startDate - Start date string (YYYY-MM-DD)
 * @param endDate - End date string (YYYY-MM-DD)
 * @returns Number of days between the dates
 */
export function daysBetween(startDate: string, endDate: string): number {
  const start = parseDateSafe(startDate);
  const end = parseDateSafe(endDate);
  
  const diffTime = Math.abs(end.getTime() - start.getTime());
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  
  return diffDays;
}

/**
 * Get a date string in YYYY-MM-DD format from a Date object.
 * 
 * @param date - Date object
 * @returns Date string in YYYY-MM-DD format
 */
export function toISODateString(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  
  return `${year}-${month}-${day}`;
}

/**
 * Add days to a date string.
 * 
 * @param dateStr - Date string in YYYY-MM-DD format
 * @param days - Number of days to add (can be negative)
 * @returns New date string in YYYY-MM-DD format
 */
export function addDays(dateStr: string, days: number): string {
  const date = parseDateSafe(dateStr);
  date.setDate(date.getDate() + days);
  return toISODateString(date);
}

/**
 * Compare two date strings.
 * 
 * @param date1 - First date string (YYYY-MM-DD)
 * @param date2 - Second date string (YYYY-MM-DD)
 * @returns -1 if date1 < date2, 0 if equal, 1 if date1 > date2
 */
export function compareDates(date1: string, date2: string): number {
  const d1 = parseDateSafe(date1);
  const d2 = parseDateSafe(date2);
  
  if (d1 < d2) return -1;
  if (d1 > d2) return 1;
  return 0;
}

/**
 * Format a date range.
 * 
 * @param startDate - Start date string (YYYY-MM-DD)
 * @param endDate - End date string (YYYY-MM-DD)
 * @param separator - Separator between dates (default: ' - ')
 * @returns Formatted date range string
 * 
 * @example
 * formatDateRange('2025-09-03', '2031-09-03') // Returns: "Sep 3, 2025 - Sep 3, 2031"
 */
export function formatDateRange(
  startDate: string,
  endDate: string,
  separator: string = ' - '
): string {
  return `${formatDateSafe(startDate)}${separator}${formatDateSafe(endDate)}`;
}
