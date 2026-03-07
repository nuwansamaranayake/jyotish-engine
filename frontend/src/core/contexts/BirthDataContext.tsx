import React, { createContext, useContext, useState, ReactNode } from 'react';
import type { BirthData } from '@/shared/types';

interface BirthDataContextType {
  birthData: BirthData | null;
  setBirthData: (data: BirthData | null) => void;
  chartCalculated: boolean;
  setChartCalculated: (calculated: boolean) => void;
  comprehensiveChart: any | null;
  setComprehensiveChart: (chart: any | null) => void;
}

const BirthDataContext = createContext<BirthDataContextType | undefined>(undefined);

export function BirthDataProvider({ children }: { children: ReactNode }) {
  const [birthData, setBirthData] = useState<BirthData | null>(() => {
    // Try to load from sessionStorage
    const stored = sessionStorage.getItem('birthData');
    return stored ? JSON.parse(stored) : null;
  });
  
  const [chartCalculated, setChartCalculated] = useState<boolean>(() => {
    // Check if chart was calculated in this session
    const calculated = sessionStorage.getItem('chartCalculated');
    return calculated === 'true';
  });
  
  const [comprehensiveChart, setComprehensiveChart] = useState<any | null>(() => {
    // Try to load from sessionStorage
    const stored = sessionStorage.getItem('comprehensiveChart');
    return stored ? JSON.parse(stored) : null;
  });

  const handleSetBirthData = (data: BirthData | null) => {
    setBirthData(data);
    if (data) {
      sessionStorage.setItem('birthData', JSON.stringify(data));
    } else {
      sessionStorage.removeItem('birthData');
      // Clear chart calculated state when birth data is cleared
      handleSetChartCalculated(false);
    }
  };
  
  const handleSetChartCalculated = (calculated: boolean) => {
    setChartCalculated(calculated);
    sessionStorage.setItem('chartCalculated', calculated.toString());
  };
  
  const handleSetComprehensiveChart = (chart: any | null) => {
    setComprehensiveChart(chart);
    if (chart) {
      sessionStorage.setItem('comprehensiveChart', JSON.stringify(chart));
    } else {
      sessionStorage.removeItem('comprehensiveChart');
    }
  };

  return (
    <BirthDataContext.Provider value={{ 
      birthData, 
      setBirthData: handleSetBirthData,
      chartCalculated,
      setChartCalculated: handleSetChartCalculated,
      comprehensiveChart,
      setComprehensiveChart: handleSetComprehensiveChart
    }}>
      {children}
    </BirthDataContext.Provider>
  );
}

export function useBirthData() {
  const context = useContext(BirthDataContext);
  if (!context) {
    throw new Error('useBirthData must be used within BirthDataProvider');
  }
  return context;
}
