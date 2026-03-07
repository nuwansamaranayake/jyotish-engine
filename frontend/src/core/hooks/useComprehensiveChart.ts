import { useBirthData } from '../contexts/BirthDataContext';

/**
 * Hook to access comprehensive chart data from context
 * All modules should use this instead of making individual API calls
 */
export function useComprehensiveChart() {
  const { comprehensiveChart } = useBirthData();
  
  return {
    chart: comprehensiveChart,
    isLoaded: !!comprehensiveChart,
  };
}
